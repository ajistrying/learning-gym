// Room bookings API, layered:
//   handler  (HTTP in/out: auth header, status codes, JSON shape)
//   parse    (unknown body -> typed input)
//   service  (business rules, in domain terms)
//   repository (storage, rows <-> domain objects)
import type { Request, Response } from "./http.ts"
import type { BookingRow, Db } from "./db.ts"

export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }
const ok = <T>(value: T): Result<T, never> => ({ ok: true, value })
const err = <E>(error: E): Result<never, E> => ({ ok: false, error })

export type User = { id: string; name: string; role: "member" | "guest" | "admin" }
export type Room = { id: string; name: string }
export type Booking = { id: number; roomId: string; userId: string; title: string; start: Date; end: Date }
export type NewBooking = Omit<Booking, "id">
export type CreateBookingInput = { roomId: string; title: string; start: Date; end: Date }

export interface BookingRepository {
  findUserByToken(token: string): Promise<User | undefined>
  findRoom(id: string): Promise<Room | undefined>
  bookingsInRoom(roomId: string): Promise<Booking[]>
  findBooking(id: number): Promise<Booking | undefined>
  add(booking: NewBooking): Promise<Booking>
  remove(id: number): Promise<void>
}

export type BookingError =
  | { kind: "room-not-found" }
  | { kind: "too-long"; limitMinutes: number }
  | { kind: "conflict"; bookingId: number }
  | { kind: "booking-not-found" }
  | { kind: "forbidden" }

// ---- parse: the typed boundary -----------------------------------------------------------------

function isoDate(value: unknown): Date | undefined {
  if (typeof value !== "string") return undefined
  const date = new Date(value)
  return isNaN(date.getTime()) ? undefined : date
}

export function parseCreateBooking(body: unknown): Result<CreateBookingInput, string> {
  if (typeof body !== "object" || body === null || Array.isArray(body)) return err("body must be an object")
  const b = body as Record<string, unknown>
  if (typeof b.roomId !== "string" || b.roomId === "") return err("roomId is required")
  const title = typeof b.title === "string" ? b.title.trim() : ""
  if (title === "") return err("title is required")
  if (title.length > 80) return err("title is too long")
  const start = isoDate(b.start)
  if (!start) return err("start must be an ISO date")
  const end = isoDate(b.end)
  if (!end) return err("end must be an ISO date")
  if (end <= start) return err("end must be after start")
  return ok({ roomId: b.roomId, title, start, end })
}

// ---- service: business rules, no HTTP and no rows ----------------------------------------------

const minutesBetween = (start: Date, end: Date) => (end.getTime() - start.getTime()) / 60_000

export class BookingService {
  readonly #repo: BookingRepository

  constructor(repo: BookingRepository) {
    this.#repo = repo
  }

  // shortcut: check-then-insert can race; a real database needs a transaction or an exclusion constraint.
  async create(user: User, input: CreateBookingInput): Promise<Result<Booking, BookingError>> {
    const room = await this.#repo.findRoom(input.roomId)
    if (!room) return err({ kind: "room-not-found" })
    const limitMinutes = user.role === "guest" ? 60 : 240
    if (minutesBetween(input.start, input.end) > limitMinutes) return err({ kind: "too-long", limitMinutes })
    const clash = (await this.#repo.bookingsInRoom(room.id)).find((b) => b.start < input.end && input.start < b.end)
    if (clash) return err({ kind: "conflict", bookingId: clash.id })
    return ok(await this.#repo.add({ ...input, roomId: room.id, userId: user.id }))
  }

  async cancel(user: User, bookingId: number): Promise<Result<Booking, BookingError>> {
    const booking = await this.#repo.findBooking(bookingId)
    if (!booking) return err({ kind: "booking-not-found" })
    if (booking.userId !== user.id && user.role !== "admin") return err({ kind: "forbidden" })
    await this.#repo.remove(bookingId)
    return ok(booking)
  }
}

// ---- repository adapter: rows <-> domain objects -----------------------------------------------

const toBooking = (row: BookingRow): Booking => ({
  id: row.id,
  roomId: row.room_id,
  userId: row.user_id,
  title: row.title,
  start: new Date(row.starts_at),
  end: new Date(row.ends_at),
})

export class DbBookingRepository implements BookingRepository {
  readonly #db: Db

  constructor(db: Db) {
    this.#db = db
  }

  async findUserByToken(token: string) {
    const userId = this.#db.sessions.get(token)
    return userId === undefined ? undefined : this.#db.users.get(userId)
  }

  async findRoom(id: string) {
    return this.#db.rooms.get(id)
  }

  async bookingsInRoom(roomId: string) {
    return this.#db.bookings.filter((row) => row.room_id === roomId).map(toBooking)
  }

  async findBooking(id: number) {
    const row = this.#db.bookings.find((r) => r.id === id)
    return row && toBooking(row)
  }

  async add(booking: NewBooking) {
    const row: BookingRow = {
      id: this.#db.nextBookingId++,
      room_id: booking.roomId,
      user_id: booking.userId,
      title: booking.title,
      starts_at: booking.start.toISOString(),
      ends_at: booking.end.toISOString(),
    }
    this.#db.bookings.push(row)
    return toBooking(row)
  }

  async remove(id: number) {
    this.#db.bookings = this.#db.bookings.filter((r) => r.id !== id)
  }
}

// ---- handlers: HTTP only -----------------------------------------------------------------------

const STATUS: Record<BookingError["kind"], number> = {
  "room-not-found": 404,
  "too-long": 422,
  conflict: 409,
  "booking-not-found": 404,
  forbidden: 403,
}

function errorBody(error: BookingError): Record<string, unknown> {
  switch (error.kind) {
    case "room-not-found":
      return { error: "room not found" }
    case "too-long":
      return { error: `bookings are limited to ${error.limitMinutes} minutes` }
    case "conflict":
      return { error: "room is already booked", conflictWith: error.bookingId }
    case "booking-not-found":
      return { error: "booking not found" }
    case "forbidden":
      return { error: "not your booking" }
  }
}

/** Resolves the caller, or answers 401 and returns undefined. */
async function authenticate(req: Request, res: Response, repo: BookingRepository): Promise<User | undefined> {
  const header = req.headers["authorization"]
  if (!header?.startsWith("Bearer ")) {
    res.status(401).json({ error: "missing token" })
    return undefined
  }
  const user = await repo.findUserByToken(header.slice("Bearer ".length))
  if (!user) res.status(401).json({ error: "invalid token" })
  return user
}

export function createBookingRoutes(db: Db) {
  const repo = new DbBookingRepository(db)
  const service = new BookingService(repo)

  return {
    // POST /bookings
    async createBooking(req: Request, res: Response): Promise<void> {
      const user = await authenticate(req, res, repo)
      if (!user) return
      const input = parseCreateBooking(req.body)
      if (!input.ok) return void res.status(400).json({ error: input.error })
      const result = await service.create(user, input.value)
      if (!result.ok) return void res.status(STATUS[result.error.kind]).json(errorBody(result.error))

      const booking = result.value
      const room = await repo.findRoom(booking.roomId)
      res.status(201).json({
        id: booking.id,
        room: { id: booking.roomId, name: room?.name },
        title: booking.title,
        start: booking.start.toISOString(),
        end: booking.end.toISOString(),
        durationMinutes: minutesBetween(booking.start, booking.end),
        bookedBy: user.name,
      })
    },

    // DELETE /bookings/:id
    async cancelBooking(req: Request, res: Response): Promise<void> {
      const user = await authenticate(req, res, repo)
      if (!user) return
      const id = Number(req.params.id)
      if (!Number.isInteger(id) || id < 1) return void res.status(400).json({ error: "invalid booking id" })
      const result = await service.cancel(user, id)
      if (!result.ok) return void res.status(STATUS[result.error.kind]).json(errorBody(result.error))
      res.status(204).end()
    },
  }
}
