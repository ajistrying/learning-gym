// Leveled problem: hotel room booking with availability search, upgrades and a waitlist.

type Room = { id: string; type: string; price: number }
type Booking = { id: string; guest: string; room: string; checkIn: number; checkOut: number }
type WaitStatus = { kind: "waiting" } | { kind: "booked"; bookingId: string } | { kind: "left" }
type WaitEntry = { id: string; guest: string; type: string; checkIn: number; checkOut: number; status: WaitStatus }

const byText = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0)

export class Hotel {
  private rooms = new Map<string, Room>()
  private bookings = new Map<string, Booking>() // insertion order = creation order
  private tiers: string[] = []
  private waitlist: WaitEntry[] = []
  private nextBooking = 1
  private nextEntry = 1

  /** Nights are half-open [checkIn, checkOut): leaving on day 5 and arriving on day 5 don't clash. */
  private isFree(roomId: string, checkIn: number, checkOut: number, ignoreId?: string): boolean {
    for (const b of this.bookings.values()) {
      if (b.room === roomId && b.id !== ignoreId && b.checkIn < checkOut && checkIn < b.checkOut) return false
    }
    return true
  }

  private create(guestId: string, roomId: string, checkIn: number, checkOut: number): string {
    const id = `b${this.nextBooking++}`
    this.bookings.set(id, { id, guest: guestId, room: roomId, checkIn, checkOut })
    return id
  }

  /** Give freed or new capacity to waiting entries, oldest first. Runs after every change that can free a room. */
  private promote(): void {
    for (const entry of this.waitlist) {
      if (entry.status.kind !== "waiting") continue
      const id = this.bookAny(entry.guest, entry.type, entry.checkIn, entry.checkOut)
      if (id !== null) entry.status = { kind: "booked", bookingId: id }
    }
  }

  // ---- level 1 ----

  addRoom(roomId: string, type: string, price: number): boolean {
    if (this.rooms.has(roomId)) return false
    this.rooms.set(roomId, { id: roomId, type, price })
    this.promote()
    return true
  }

  book(guestId: string, roomId: string, checkIn: number, checkOut: number): string | null {
    if (!this.rooms.has(roomId) || checkIn >= checkOut || !this.isFree(roomId, checkIn, checkOut)) return null
    return this.create(guestId, roomId, checkIn, checkOut)
  }

  cancel(bookingId: string): boolean {
    if (!this.bookings.delete(bookingId)) return false
    this.promote()
    return true
  }

  getBooking(bookingId: string): string | null {
    const b = this.bookings.get(bookingId)
    return b ? `${b.guest} ${b.room} ${b.checkIn}-${b.checkOut}` : null
  }

  // ---- level 2 ----

  availableRooms(type: string, checkIn: number, checkOut: number): string[] {
    if (checkIn >= checkOut) return []
    return [...this.rooms.values()]
      .filter((r) => r.type === type && this.isFree(r.id, checkIn, checkOut))
      .sort((a, b) => a.price - b.price || byText(a.id, b.id))
      .map((r) => r.id)
  }

  bookAny(guestId: string, type: string, checkIn: number, checkOut: number): string | null {
    const i = this.tiers.indexOf(type)
    for (const t of i < 0 ? [type] : this.tiers.slice(i)) {
      const room = this.availableRooms(t, checkIn, checkOut)[0]
      if (room !== undefined) return this.create(guestId, room, checkIn, checkOut)
    }
    return null
  }

  guestBookings(guestId: string): string[] {
    return [...this.bookings.values()]
      .filter((b) => b.guest === guestId)
      .sort((a, b) => a.checkIn - b.checkIn) // stable: same check-in keeps creation order
      .map((b) => b.id)
  }

  // ---- level 3 ----

  setTiers(types: string[]): void {
    this.tiers = [...types]
  }

  modify(bookingId: string, checkIn: number, checkOut: number): boolean {
    const b = this.bookings.get(bookingId)
    if (!b || checkIn >= checkOut || !this.isFree(b.room, checkIn, checkOut, b.id)) return false
    b.checkIn = checkIn
    b.checkOut = checkOut
    this.promote()
    return true
  }

  // ---- level 4 ----

  joinWaitlist(guestId: string, type: string, checkIn: number, checkOut: number): string | null {
    if (checkIn >= checkOut) return null
    const id = `w${this.nextEntry++}`
    this.waitlist.push({ id, guest: guestId, type, checkIn, checkOut, status: { kind: "waiting" } })
    this.promote()
    return id
  }

  leaveWaitlist(entryId: string): boolean {
    const entry = this.waitlist.find((e) => e.id === entryId)
    if (entry?.status.kind !== "waiting") return false
    entry.status = { kind: "left" }
    return true
  }

  waitlistStatus(entryId: string): string | null {
    const entry = this.waitlist.find((e) => e.id === entryId)
    if (!entry) return null
    switch (entry.status.kind) {
      case "waiting": {
        const waiting = this.waitlist.filter((e) => e.status.kind === "waiting")
        return `waiting ${waiting.indexOf(entry) + 1}`
      }
      case "booked":
        return `booked ${entry.status.bookingId}`
      case "left":
        return "left"
    }
  }
}
