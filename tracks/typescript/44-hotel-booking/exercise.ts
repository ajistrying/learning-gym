// Leveled problem: hotel room booking with availability search, upgrades and a waitlist.
// Implement one level at a time (see lesson.md). Days are integers; a stay covers the nights
// [checkIn, checkOut), so checking out on day 5 and checking in on day 5 do not overlap.

export class Hotel {
  // ---- level 1 ----

  /** Add a room. False if `roomId` already exists. */
  addRoom(roomId: string, type: string, price: number): boolean {
    throw new Error("not implemented")
  }

  /** Book a specific room; returns "b1", "b2", ... or null (unknown room, empty range, or overlap). */
  book(guestId: string, roomId: string, checkIn: number, checkOut: number): string | null {
    throw new Error("not implemented")
  }

  /** Cancel an active booking. False if unknown or already cancelled. */
  cancel(bookingId: string): boolean {
    throw new Error("not implemented")
  }

  /** "guest room checkIn-checkOut", e.g. "ann 101 3-5", or null if not an active booking. */
  getBooking(bookingId: string): string | null {
    throw new Error("not implemented")
  }

  // ---- level 2 ----

  /** Rooms of `type` free for every night of the range, cheapest first, ties by room id ascending. */
  availableRooms(type: string, checkIn: number, checkOut: number): string[] {
    throw new Error("not implemented")
  }

  /** Book the first room `availableRooms` would list; null if none. (Level 3 adds upgrades.) */
  bookAny(guestId: string, type: string, checkIn: number, checkOut: number): string | null {
    throw new Error("not implemented")
  }

  /** The guest's active booking ids, by check-in day, ties in booking order. */
  guestBookings(guestId: string): string[] {
    throw new Error("not implemented")
  }

  // ---- level 3 ----

  /** Room types from lowest to highest tier, e.g. ["standard", "deluxe", "suite"]. Replaces any previous order. */
  setTiers(types: string[]): void {
    throw new Error("not implemented")
  }

  /** Move a booking to new dates in the same room. False if unknown, empty range, or it would overlap another booking. */
  modify(bookingId: string, checkIn: number, checkOut: number): boolean {
    throw new Error("not implemented")
  }

  // ---- level 4 ----

  /** Queue a request like `bookAny`'s; returns "w1", "w2", ... (null for an empty range). */
  joinWaitlist(guestId: string, type: string, checkIn: number, checkOut: number): string | null {
    throw new Error("not implemented")
  }

  /** Withdraw a waiting entry. False if unknown or no longer waiting. */
  leaveWaitlist(entryId: string): boolean {
    throw new Error("not implemented")
  }

  /** "waiting <position>", "booked <bookingId>", "left", or null if unknown. */
  waitlistStatus(entryId: string): string | null {
    throw new Error("not implemented")
  }
}
