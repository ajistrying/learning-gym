import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { BookingService, createBookingRoutes, parseCreateBooking } from "./exercise.ts"
import type { Booking, BookingRepository, NewBooking, Room, User } from "./exercise.ts"
import { createDb } from "./db.ts"
import type { Request, Response } from "./http.ts"

// ---- helpers -----------------------------------------------------------------------------------

function fakeRes() {
  const out: { status?: number; body?: unknown; ended: boolean } = { ended: false }
  const res: Response = {
    status(code) {
      out.status = code
      return res
    },
    json(body) {
      out.body = body
    },
    end() {
      out.ended = true
    },
  }
  return { res, out }
}

function seededDb() {
  const db = createDb()
  db.users.set("u1", { id: "u1", name: "Ana", role: "member" })
  db.users.set("u2", { id: "u2", name: "Gus", role: "guest" })
  db.users.set("u3", { id: "u3", name: "Root", role: "admin" })
  db.sessions.set("tok-ana", "u1").set("tok-gus", "u2").set("tok-root", "u3")
  db.rooms.set("r1", { id: "r1", name: "Atlas" })
  return db
}

const req = (token: string | undefined, body: unknown = {}, params: Record<string, string> = {}): Request => ({
  headers: { authorization: token === undefined ? undefined : `Bearer ${token}` },
  params,
  body,
})

const slot = (start: string, end: string, extra: object = {}) => ({
  roomId: "r1",
  title: "  Planning  ",
  start: `2026-03-02T${start}:00.000Z`,
  end: `2026-03-02T${end}:00.000Z`,
  ...extra,
})

async function post(db: ReturnType<typeof createDb>, token: string | undefined, body: unknown) {
  const { res, out } = fakeRes()
  await createBookingRoutes(db).createBooking(req(token, body), res)
  return out
}

// ---- 1. characterization: POST /bookings through the HTTP layer -------------------------------

describe("POST /bookings (characterization)", () => {
  test("201 with the formatted booking, and the row is stored", async () => {
    const db = seededDb()
    const out = await post(db, "tok-ana", slot("09:00", "10:30"))
    assert.equal(out.status, 201)
    assert.deepEqual(out.body, {
      id: 1,
      room: { id: "r1", name: "Atlas" },
      title: "Planning",
      start: "2026-03-02T09:00:00.000Z",
      end: "2026-03-02T10:30:00.000Z",
      durationMinutes: 90,
      bookedBy: "Ana",
    })
    assert.deepEqual(db.bookings, [
      { id: 1, room_id: "r1", user_id: "u1", title: "Planning", starts_at: "2026-03-02T09:00:00.000Z", ends_at: "2026-03-02T10:30:00.000Z" },
    ])
  })

  test("401 without a token or with an unknown one", async () => {
    const db = seededDb()
    assert.deepEqual(await post(db, undefined, slot("09:00", "10:00")), { status: 401, body: { error: "missing token" }, ended: false })
    assert.deepEqual((await post(db, "nope", slot("09:00", "10:00"))).body, { error: "invalid token" })
  })

  test("400 for each validation failure, first failure wins", async () => {
    const db = seededDb()
    const cases: Array<[unknown, string]> = [
      [[], "body must be an object"],
      [{ ...slot("09:00", "10:00"), roomId: "" }, "roomId is required"],
      [{ ...slot("09:00", "10:00"), title: "   " }, "title is required"],
      [{ ...slot("09:00", "10:00"), title: "x".repeat(81) }, "title is too long"],
      [{ ...slot("09:00", "10:00"), start: "tuesday" }, "start must be an ISO date"],
      [{ ...slot("09:00", "10:00"), end: 42 }, "end must be an ISO date"],
      [slot("10:00", "10:00"), "end must be after start"],
    ]
    for (const [body, error] of cases) {
      assert.deepEqual(await post(db, "tok-ana", body), { status: 400, body: { error }, ended: false }, error)
    }
    assert.equal(db.bookings.length, 0)
  })

  test("404 unknown room, 422 too long (guests get 60 minutes, members 240)", async () => {
    const db = seededDb()
    assert.deepEqual((await post(db, "tok-ana", { ...slot("09:00", "10:00"), roomId: "r9" })).status, 404)
    assert.deepEqual(await post(db, "tok-gus", slot("09:00", "10:01")), {
      status: 422, body: { error: "bookings are limited to 60 minutes" }, ended: false,
    })
    assert.equal((await post(db, "tok-gus", slot("09:00", "10:00"))).status, 201)
    assert.deepEqual((await post(db, "tok-ana", slot("11:00", "15:01"))).body, { error: "bookings are limited to 240 minutes" })
  })

  test("409 on overlap; back-to-back bookings are fine", async () => {
    const db = seededDb()
    await post(db, "tok-ana", slot("09:00", "10:00"))
    assert.deepEqual(await post(db, "tok-gus", slot("09:30", "10:30")), {
      status: 409, body: { error: "room is already booked", conflictWith: 1 }, ended: false,
    })
    assert.equal((await post(db, "tok-gus", slot("10:00", "11:00"))).status, 201)
  })
})

// ---- 2. the typed boundary ---------------------------------------------------------------------

describe("parseCreateBooking", () => {
  test("returns typed input with Dates and a trimmed title", () => {
    assert.deepEqual(parseCreateBooking(slot("09:00", "10:00")), {
      ok: true,
      value: { roomId: "r1", title: "Planning", start: new Date("2026-03-02T09:00:00Z"), end: new Date("2026-03-02T10:00:00Z") },
    })
  })

  test("returns the first error message", () => {
    assert.deepEqual(parseCreateBooking(null), { ok: false, error: "body must be an object" })
    assert.deepEqual(parseCreateBooking({ roomId: "r1" }), { ok: false, error: "title is required" })
  })
})

// ---- 3. the service, with a hand-written fake repository (no HTTP, no rows) --------------------

const ana: User = { id: "u1", name: "Ana", role: "member" }
const gus: User = { id: "u2", name: "Gus", role: "guest" }
const root: User = { id: "u3", name: "Root", role: "admin" }
const at = (hhmm: string) => new Date(`2026-03-02T${hhmm}:00Z`)

function fakeRepo(rooms: Room[] = [{ id: "r1", name: "Atlas" }]): BookingRepository & { bookings: Booking[] } {
  const bookings: Booking[] = []
  return {
    bookings,
    findUserByToken: async () => undefined,
    findRoom: async (id) => rooms.find((r) => r.id === id),
    bookingsInRoom: async (roomId) => bookings.filter((b) => b.roomId === roomId),
    findBooking: async (id) => bookings.find((b) => b.id === id),
    add: async (b: NewBooking) => {
      const booking = { ...b, id: 100 + bookings.length }
      bookings.push(booking)
      return booking
    },
    remove: async (id) => {
      bookings.splice(bookings.findIndex((b) => b.id === id), 1)
    },
  }
}

describe("BookingService", () => {
  const input = (start: string, end: string, roomId = "r1") => ({ roomId, title: "T", start: at(start), end: at(end) })

  test("create stores the booking for the user", async () => {
    const repo = fakeRepo()
    const result = await new BookingService(repo).create(ana, input("09:00", "10:00"))
    const expected = { id: 100, roomId: "r1", userId: "u1", title: "T", start: at("09:00"), end: at("10:00") }
    assert.deepEqual(result, { ok: true, value: expected })
    assert.deepEqual(repo.bookings, [expected])
  })

  test("create's business errors are values", async () => {
    const service = new BookingService(fakeRepo())
    assert.deepEqual(await service.create(ana, input("09:00", "10:00", "r9")), { ok: false, error: { kind: "room-not-found" } })
    assert.deepEqual(await service.create(gus, input("09:00", "10:30")), { ok: false, error: { kind: "too-long", limitMinutes: 60 } })
    await service.create(ana, input("09:00", "10:00"))
    assert.deepEqual(await service.create(gus, input("09:59", "10:30")), { ok: false, error: { kind: "conflict", bookingId: 100 } })
  })

  test("cancel: owner or admin only", async () => {
    const repo = fakeRepo()
    const service = new BookingService(repo)
    await service.create(ana, input("09:00", "10:00"))
    await service.create(ana, input("11:00", "12:00"))
    assert.deepEqual(await service.cancel(gus, 100), { ok: false, error: { kind: "forbidden" } })
    assert.equal((await service.cancel(ana, 100)).ok, true)
    assert.equal((await service.cancel(root, 101)).ok, true)
    assert.deepEqual(repo.bookings, [])
    assert.deepEqual(await service.cancel(ana, 100), { ok: false, error: { kind: "booking-not-found" } })
  })
})

// ---- 4. the new endpoint: DELETE /bookings/:id -------------------------------------------------

describe("DELETE /bookings/:id", () => {
  async function del(db: ReturnType<typeof createDb>, token: string | undefined, id: string) {
    const { res, out } = fakeRes()
    await createBookingRoutes(db).cancelBooking(req(token, undefined, { id }), res)
    return out
  }

  test("204 for the owner, and the booking is gone", async () => {
    const db = seededDb()
    await post(db, "tok-ana", slot("09:00", "10:00"))
    assert.deepEqual(await del(db, "tok-ana", "1"), { status: 204, ended: true })
    assert.deepEqual(db.bookings, [])
  })

  test("403 for someone else, 204 for an admin", async () => {
    const db = seededDb()
    await post(db, "tok-ana", slot("09:00", "10:00"))
    assert.deepEqual(await del(db, "tok-gus", "1"), { status: 403, body: { error: "not your booking" }, ended: false })
    assert.equal(db.bookings.length, 1)
    assert.equal((await del(db, "tok-root", "1")).status, 204)
  })

  test("401, 400 and 404", async () => {
    const db = seededDb()
    assert.deepEqual((await del(db, undefined, "1")).body, { error: "missing token" })
    assert.deepEqual(await del(db, "tok-ana", "abc"), { status: 400, body: { error: "invalid booking id" }, ended: false })
    assert.deepEqual(await del(db, "tok-ana", "7"), { status: 404, body: { error: "booking not found" }, ended: false })
  })
})
