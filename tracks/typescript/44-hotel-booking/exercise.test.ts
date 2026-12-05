import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { Hotel } from "./exercise.ts"

function hotel(): Hotel {
  const h = new Hotel()
  h.addRoom("101", "standard", 100)
  h.addRoom("102", "standard", 80)
  h.addRoom("103", "standard", 100)
  h.addRoom("201", "deluxe", 150)
  h.addRoom("301", "suite", 300)
  return h
}

describe("level 1", () => {
  test("rooms can only be added once", () => {
    const h = new Hotel()
    assert.equal(h.addRoom("101", "standard", 100), true)
    assert.equal(h.addRoom("101", "suite", 300), false)
  })

  test("book returns sequential ids and getBooking describes them", () => {
    const h = hotel()
    assert.equal(h.book("ann", "101", 3, 5), "b1")
    assert.equal(h.book("bob", "102", 3, 5), "b2")
    assert.equal(h.getBooking("b1"), "ann 101 3-5")
    assert.equal(h.getBooking("b9"), null)
  })

  test("overlapping stays in the same room are refused", () => {
    const h = hotel()
    h.book("ann", "101", 3, 6)
    assert.equal(h.book("bob", "101", 5, 8), null)
    assert.equal(h.book("bob", "101", 1, 4), null)
    assert.equal(h.book("bob", "101", 4, 5), null)
    assert.equal(h.book("bob", "101", 2, 9), null)
  })

  test("back-to-back stays are fine", () => {
    const h = hotel()
    h.book("ann", "101", 3, 5)
    assert.equal(h.book("bob", "101", 5, 7), "b2")
    assert.equal(h.book("cat", "101", 1, 3), "b3")
  })

  test("unknown rooms and empty ranges are refused", () => {
    const h = hotel()
    assert.equal(h.book("ann", "999", 1, 2), null)
    assert.equal(h.book("ann", "101", 4, 4), null)
    assert.equal(h.book("ann", "101", 5, 4), null)
  })

  test("cancel frees the nights; ids are not reused", () => {
    const h = hotel()
    h.book("ann", "101", 3, 5)
    assert.equal(h.cancel("b1"), true)
    assert.equal(h.cancel("b1"), false)
    assert.equal(h.cancel("nope"), false)
    assert.equal(h.getBooking("b1"), null)
    assert.equal(h.book("bob", "101", 3, 5), "b2")
  })
})

describe("level 2", () => {
  test("availableRooms sorts by price, then room id", () => {
    const h = hotel()
    assert.deepEqual(h.availableRooms("standard", 1, 3), ["102", "101", "103"])
    assert.deepEqual(h.availableRooms("suite", 1, 3), ["301"])
    assert.deepEqual(h.availableRooms("penthouse", 1, 3), [])
  })

  test("availableRooms leaves out rooms busy on any night of the range", () => {
    const h = hotel()
    h.book("ann", "102", 4, 6)
    assert.deepEqual(h.availableRooms("standard", 1, 5), ["101", "103"])
    assert.deepEqual(h.availableRooms("standard", 6, 9), ["102", "101", "103"])
    assert.deepEqual(h.availableRooms("standard", 5, 5), [])
  })

  test("bookAny takes the cheapest free room of the type", () => {
    const h = hotel()
    assert.equal(h.bookAny("ann", "standard", 1, 3), "b1")
    assert.equal(h.getBooking("b1"), "ann 102 1-3")
    assert.equal(h.bookAny("bob", "standard", 2, 4), "b2")
    assert.equal(h.getBooking("b2"), "bob 101 2-4")
  })

  test("bookAny returns null when the type is full or unknown", () => {
    const h = hotel()
    assert.notEqual(h.bookAny("ann", "deluxe", 1, 3), null)
    assert.equal(h.bookAny("bob", "deluxe", 2, 4), null)
    assert.equal(h.bookAny("bob", "penthouse", 2, 4), null)
  })

  test("guestBookings orders by check-in, ties by booking order, and drops cancelled", () => {
    const h = hotel()
    h.book("ann", "101", 10, 12) // b1
    h.book("ann", "102", 2, 4) // b2
    h.book("bob", "103", 1, 2) // b3
    h.book("ann", "103", 10, 11) // b4
    h.book("ann", "201", 5, 6) // b5
    h.cancel("b5")
    assert.deepEqual(h.guestBookings("ann"), ["b2", "b1", "b4"])
    assert.deepEqual(h.guestBookings("zed"), [])
  })
})

describe("level 3", () => {
  test("bookAny upgrades to the next tier when the requested type is full", () => {
    const h = hotel()
    h.setTiers(["standard", "deluxe", "suite"])
    for (const g of ["a", "b", "c"]) h.bookAny(g, "standard", 1, 3)
    assert.equal(h.bookAny("dan", "standard", 1, 3), "b4")
    assert.equal(h.getBooking("b4"), "dan 201 1-3")
    assert.equal(h.bookAny("eve", "standard", 1, 3), "b5")
    assert.equal(h.getBooking("b5"), "eve 301 1-3")
    assert.equal(h.bookAny("fay", "standard", 1, 3), null)
  })

  test("upgrades never go down a tier", () => {
    const h = hotel()
    h.setTiers(["standard", "deluxe", "suite"])
    h.bookAny("ann", "suite", 1, 3)
    assert.equal(h.bookAny("bob", "suite", 1, 3), null)
    assert.notEqual(h.bookAny("bob", "standard", 1, 3), null)
  })

  test("types outside the tier list never upgrade", () => {
    const h = hotel()
    h.addRoom("401", "loft", 200)
    h.setTiers(["standard", "deluxe", "suite"])
    h.bookAny("ann", "loft", 1, 3)
    assert.equal(h.bookAny("bob", "loft", 1, 3), null)
  })

  test("setTiers replaces the previous order", () => {
    const h = hotel()
    h.setTiers(["standard", "suite"])
    h.setTiers(["deluxe", "suite"])
    h.bookAny("ann", "deluxe", 1, 3)
    assert.equal(h.bookAny("bob", "deluxe", 1, 3), "b2")
    assert.equal(h.getBooking("b2"), "bob 301 1-3")
    for (const g of ["a", "b", "c"]) h.bookAny(g, "standard", 5, 6)
    assert.equal(h.bookAny("dan", "standard", 5, 6), null)
  })

  test("modify moves a booking, and may overlap its own old nights", () => {
    const h = hotel()
    h.book("ann", "101", 3, 6)
    assert.equal(h.modify("b1", 4, 8), true)
    assert.equal(h.getBooking("b1"), "ann 101 4-8")
    assert.equal(h.book("bob", "101", 3, 4), "b2")
  })

  test("modify refuses clashes, empty ranges and unknown ids, changing nothing", () => {
    const h = hotel()
    h.book("ann", "101", 1, 3)
    h.book("bob", "101", 5, 7)
    assert.equal(h.modify("b1", 2, 6), false)
    assert.equal(h.modify("b1", 3, 3), false)
    assert.equal(h.modify("b9", 1, 2), false)
    assert.equal(h.getBooking("b1"), "ann 101 1-3")
    assert.equal(h.modify("b1", 3, 5), true)
  })
})

describe("level 4", () => {
  function full(): Hotel {
    const h = new Hotel()
    h.addRoom("101", "standard", 100)
    h.addRoom("201", "deluxe", 150)
    h.book("ann", "101", 1, 5) // b1
    h.book("bob", "201", 1, 5) // b2
    return h
  }

  test("joining a full hotel waits in line", () => {
    const h = full()
    assert.equal(h.joinWaitlist("cat", "standard", 2, 4), "w1")
    assert.equal(h.joinWaitlist("dan", "standard", 1, 2), "w2")
    assert.equal(h.waitlistStatus("w1"), "waiting 1")
    assert.equal(h.waitlistStatus("w2"), "waiting 2")
    assert.equal(h.waitlistStatus("w9"), null)
    assert.equal(h.joinWaitlist("eve", "standard", 3, 3), null)
  })

  test("a cancellation books the first waiting entry that fits", () => {
    const h = full()
    h.joinWaitlist("cat", "standard", 2, 4)
    h.joinWaitlist("dan", "standard", 1, 2)
    h.cancel("b1")
    assert.equal(h.waitlistStatus("w1"), "booked b3")
    assert.equal(h.getBooking("b3"), "cat 101 2-4")
    // dan's night 1 is still free in 101, so he gets it too.
    assert.equal(h.waitlistStatus("w2"), "booked b4")
  })

  test("an entry that doesn't fit doesn't block the ones behind it", () => {
    const h = full()
    h.joinWaitlist("cat", "standard", 1, 9)
    h.joinWaitlist("dan", "standard", 2, 3)
    h.cancel("b1")
    assert.equal(h.waitlistStatus("w1"), "booked b3")
    assert.equal(h.waitlistStatus("w2"), "waiting 1")
  })

  test("first come, first served when only one entry can fit", () => {
    const h = full()
    h.joinWaitlist("cat", "standard", 2, 4)
    h.joinWaitlist("dan", "standard", 3, 5)
    h.cancel("b1")
    assert.equal(h.waitlistStatus("w1"), "booked b3")
    assert.equal(h.waitlistStatus("w2"), "waiting 1")
    assert.deepEqual(h.guestBookings("cat"), ["b3"])
  })

  test("joining when a room is already free books at once", () => {
    const h = full()
    assert.equal(h.joinWaitlist("cat", "standard", 5, 7), "w1")
    assert.equal(h.waitlistStatus("w1"), "booked b3")
  })

  test("promotion uses tier upgrades", () => {
    const h = full()
    h.setTiers(["standard", "deluxe"])
    h.joinWaitlist("cat", "standard", 2, 4)
    h.cancel("b2")
    assert.equal(h.waitlistStatus("w1"), "booked b3")
    assert.equal(h.getBooking("b3"), "cat 201 2-4")
  })

  test("modify and addRoom also promote waiting entries", () => {
    const h = full()
    h.joinWaitlist("cat", "standard", 1, 2)
    h.joinWaitlist("dan", "deluxe", 1, 3)
    h.modify("b1", 2, 5)
    assert.equal(h.waitlistStatus("w1"), "booked b3")
    h.addRoom("202", "deluxe", 150)
    assert.equal(h.waitlistStatus("w2"), "booked b4")
  })

  test("leaving the waitlist removes the entry from promotion and positions", () => {
    const h = full()
    h.joinWaitlist("cat", "standard", 2, 4)
    h.joinWaitlist("dan", "standard", 2, 4)
    assert.equal(h.leaveWaitlist("w1"), true)
    assert.equal(h.leaveWaitlist("w1"), false)
    assert.equal(h.leaveWaitlist("w9"), false)
    assert.equal(h.waitlistStatus("w1"), "left")
    assert.equal(h.waitlistStatus("w2"), "waiting 1")
    h.cancel("b1")
    assert.equal(h.waitlistStatus("w2"), "booked b3")
    assert.equal(h.leaveWaitlist("w2"), false)
  })
})
