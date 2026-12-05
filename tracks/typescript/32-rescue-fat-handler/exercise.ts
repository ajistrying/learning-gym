// Room bookings API (legacy). One handler does everything: authentication, validation, business
// rules, persistence and response formatting. It works; it's also 80 lines you can only test
// through fake HTTP objects, and the next endpoint (cancel) would copy half of it.
import type { Request, Response } from "./http.ts"
import type { BookingRow, Db } from "./db.ts"

export function createBookingRoutes(db: Db) {
  return {
    // POST /bookings
    async createBooking(req: Request, res: Response): Promise<void> {
      const header = req.headers["authorization"]
      if (!header || !header.startsWith("Bearer ")) {
        res.status(401).json({ error: "missing token" })
        return
      }
      const userId = db.sessions.get(header.slice("Bearer ".length))
      const user = userId === undefined ? undefined : db.users.get(userId)
      if (!user) {
        res.status(401).json({ error: "invalid token" })
        return
      }

      const body: any = req.body
      if (typeof body !== "object" || body === null || Array.isArray(body)) {
        res.status(400).json({ error: "body must be an object" })
        return
      }
      if (typeof body.roomId !== "string" || body.roomId === "") {
        res.status(400).json({ error: "roomId is required" })
        return
      }
      if (typeof body.title !== "string" || body.title.trim() === "") {
        res.status(400).json({ error: "title is required" })
        return
      }
      if (body.title.trim().length > 80) {
        res.status(400).json({ error: "title is too long" })
        return
      }
      const start = new Date(body.start)
      const end = new Date(body.end)
      if (typeof body.start !== "string" || isNaN(start.getTime())) {
        res.status(400).json({ error: "start must be an ISO date" })
        return
      }
      if (typeof body.end !== "string" || isNaN(end.getTime())) {
        res.status(400).json({ error: "end must be an ISO date" })
        return
      }
      if (end.getTime() <= start.getTime()) {
        res.status(400).json({ error: "end must be after start" })
        return
      }

      const room = db.rooms.get(body.roomId)
      if (!room) {
        res.status(404).json({ error: "room not found" })
        return
      }
      const minutes = (end.getTime() - start.getTime()) / 60_000
      const limit = user.role === "guest" ? 60 : 240
      if (minutes > limit) {
        res.status(422).json({ error: `bookings are limited to ${limit} minutes` })
        return
      }
      for (const b of db.bookings) {
        if (b.room_id === room.id && new Date(b.starts_at) < end && start < new Date(b.ends_at)) {
          res.status(409).json({ error: "room is already booked", conflictWith: b.id })
          return
        }
      }

      const row: BookingRow = {
        id: db.nextBookingId++,
        room_id: room.id,
        user_id: user.id,
        title: body.title.trim(),
        starts_at: start.toISOString(),
        ends_at: end.toISOString(),
      }
      db.bookings.push(row)

      res.status(201).json({
        id: row.id,
        room: { id: room.id, name: room.name },
        title: row.title,
        start: row.starts_at,
        end: row.ends_at,
        durationMinutes: minutes,
        bookedBy: user.name,
      })
    },

    // DELETE /bookings/:id
    async cancelBooking(req: Request, res: Response): Promise<void> {
      res.status(501).json({ error: "not implemented" })
    },
  }
}

// ---------------------------------------------------------------------------------------------
// TODO: the target layers. Implement these, then make the handlers thin. See the lesson.

export type Result<T, E> = { ok: true; value: T } | { ok: false; error: E }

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

/** Typed boundary: unknown JSON in, a valid input or the first error message out. */
export function parseCreateBooking(body: unknown): Result<CreateBookingInput, string> {
  throw new Error("not implemented")
}

export class BookingService {
  constructor(repo: BookingRepository) {
    throw new Error("not implemented")
  }

  async create(user: User, input: CreateBookingInput): Promise<Result<Booking, BookingError>> {
    throw new Error("not implemented")
  }

  async cancel(user: User, bookingId: number): Promise<Result<Booking, BookingError>> {
    throw new Error("not implemented")
  }
}
