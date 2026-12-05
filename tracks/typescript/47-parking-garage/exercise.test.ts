import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { ParkingGarage } from "./exercise.ts"

const HOUR = 3600

describe("level 1", () => {
  test("a stay is billed per started hour", () => {
    const g = new ParkingGarage({ small: 3, medium: 0, large: 0 })
    g.enter(0, "AAA", "small")
    g.enter(0, "BBB", "small")
    g.enter(0, "CCC", "small")
    assert.equal(g.exit(HOUR, "AAA"), 100)
    assert.equal(g.exit(HOUR + 1, "BBB"), 200)
    assert.equal(g.exit(3 * HOUR, "CCC"), 300)
  })

  test("the rate depends on the vehicle size, with at least one hour charged", () => {
    const g = new ParkingGarage({ small: 1, medium: 1, large: 1 })
    assert.equal(g.enter(100, "S", "small"), true)
    assert.equal(g.enter(100, "M", "medium"), true)
    assert.equal(g.enter(100, "L", "large"), true)
    assert.equal(g.exit(1100, "S"), 100)
    assert.equal(g.exit(1100, "M"), 200)
    assert.equal(g.exit(100 + 2 * HOUR, "L"), 600)
  })

  test("a plate can only be inside once", () => {
    const g = new ParkingGarage({ small: 2, medium: 0, large: 0 })
    assert.equal(g.enter(0, "AAA", "small"), true)
    assert.equal(g.enter(5, "AAA", "small"), false)
    assert.equal(g.free("small"), 1)
  })

  test("exit of an unknown plate, or twice, gives null", () => {
    const g = new ParkingGarage({ small: 1, medium: 0, large: 0 })
    assert.equal(g.exit(10, "ZZZ"), null)
    g.enter(0, "AAA", "small")
    assert.equal(g.exit(HOUR, "AAA"), 100)
    assert.equal(g.exit(2 * HOUR, "AAA"), null)
  })

  test("a full garage refuses entry until someone leaves", () => {
    const g = new ParkingGarage({ small: 1, medium: 0, large: 0 })
    assert.equal(g.enter(0, "AAA", "small"), true)
    assert.equal(g.enter(1, "BBB", "small"), false)
    assert.equal(g.free("small"), 0)
    g.exit(HOUR, "AAA")
    assert.equal(g.free("small"), 1)
    assert.equal(g.enter(HOUR, "BBB", "small"), true)
  })

  test("a large vehicle never fits a small spot", () => {
    const g = new ParkingGarage({ small: 2, medium: 0, large: 0 })
    assert.equal(g.enter(0, "BUS", "large"), false)
    assert.equal(g.free("small"), 2)
    assert.equal(g.free("large"), 0)
  })
})

describe("level 2", () => {
  test("vehicles get the lowest-numbered free spot of their size", () => {
    const g = new ParkingGarage({ small: 3, medium: 1, large: 1 })
    g.enter(0, "A", "small")
    g.enter(0, "B", "small")
    assert.equal(g.spotOf("A"), "S1")
    assert.equal(g.spotOf("B"), "S2")
    g.exit(HOUR, "A")
    g.enter(HOUR, "C", "small")
    assert.equal(g.spotOf("C"), "S1")
  })

  test("spots are numbered, not sorted as text", () => {
    const g = new ParkingGarage({ small: 11, medium: 0, large: 0 })
    for (let i = 1; i <= 10; i++) g.enter(0, `P${i}`, "small")
    assert.equal(g.spotOf("P2"), "S2")
    assert.equal(g.spotOf("P10"), "S10")
  })

  test("when its size is full, a vehicle takes the next larger size", () => {
    const g = new ParkingGarage({ small: 1, medium: 1, large: 2 })
    g.enter(0, "A", "small")
    assert.equal(g.enter(0, "B", "small"), true)
    assert.equal(g.spotOf("B"), "M1")
    assert.equal(g.enter(0, "C", "small"), true)
    assert.equal(g.spotOf("C"), "L1")
    assert.equal(g.enter(0, "D", "medium"), true)
    assert.equal(g.spotOf("D"), "L2")
    assert.equal(g.enter(0, "E", "small"), false)
  })

  test("larger vehicles never take smaller spots", () => {
    const g = new ParkingGarage({ small: 2, medium: 1, large: 0 })
    assert.equal(g.enter(0, "VAN", "medium"), true)
    assert.equal(g.enter(0, "VAN2", "medium"), false)
    assert.equal(g.enter(0, "BUS", "large"), false)
    assert.equal(g.free("small"), 2)
  })

  test("the fee follows the vehicle, not the spot", () => {
    const g = new ParkingGarage({ small: 0, medium: 0, large: 1 })
    g.enter(0, "A", "small")
    assert.equal(g.spotOf("A"), "L1")
    assert.equal(g.free("large"), 0)
    assert.equal(g.exit(HOUR, "A"), 100)
  })

  test("spotOf is null for plates that aren't inside", () => {
    const g = new ParkingGarage({ small: 1, medium: 0, large: 0 })
    assert.equal(g.spotOf("A"), null)
    g.enter(0, "A", "small")
    g.exit(HOUR, "A")
    assert.equal(g.spotOf("A"), null)
  })
})

describe("level 3", () => {
  test("a closed spot is skipped and not counted as free", () => {
    const g = new ParkingGarage({ small: 2, medium: 0, large: 0 })
    assert.equal(g.closeSpot(0, "S1"), true)
    assert.equal(g.spotState("S1"), "closed")
    assert.equal(g.free("small"), 1)
    g.enter(1, "A", "small")
    assert.equal(g.spotOf("A"), "S2")
    assert.equal(g.enter(1, "B", "small"), false)
  })

  test("closing an occupied spot waits for the vehicle to leave", () => {
    const g = new ParkingGarage({ small: 1, medium: 0, large: 0 })
    g.enter(0, "A", "small")
    assert.equal(g.closeSpot(10, "S1"), true)
    assert.equal(g.spotState("S1"), "closing")
    assert.equal(g.spotOf("A"), "S1")
    assert.equal(g.exit(HOUR, "A"), 100)
    assert.equal(g.spotState("S1"), "closed")
    assert.equal(g.free("small"), 0)
    assert.equal(g.enter(HOUR, "B", "small"), false)
  })

  test("opening reverses a closure", () => {
    const g = new ParkingGarage({ small: 2, medium: 0, large: 0 })
    g.closeSpot(0, "S1")
    g.enter(0, "A", "small") // S2
    g.closeSpot(0, "S2")
    assert.equal(g.openSpot(1, "S1"), true)
    assert.equal(g.spotState("S1"), "free")
    assert.equal(g.openSpot(1, "S2"), true)
    assert.equal(g.spotState("S2"), "occupied")
    g.exit(HOUR, "A")
    assert.equal(g.spotState("S2"), "free")
  })

  test("illegal transitions are refused", () => {
    const g = new ParkingGarage({ small: 2, medium: 0, large: 0 })
    g.enter(0, "A", "small") // S1 occupied, S2 free
    assert.equal(g.openSpot(1, "S1"), false)
    assert.equal(g.openSpot(1, "S2"), false)
    g.closeSpot(1, "S1")
    g.closeSpot(1, "S2")
    assert.equal(g.closeSpot(2, "S1"), false)
    assert.equal(g.closeSpot(2, "S2"), false)
    assert.equal(g.closeSpot(2, "X9"), false)
    assert.equal(g.openSpot(2, "X9"), false)
    assert.equal(g.spotState("X9"), null)
  })

  test("closures push vehicles to larger sizes", () => {
    const g = new ParkingGarage({ small: 1, medium: 1, large: 0 })
    g.closeSpot(0, "S1")
    g.enter(1, "A", "small")
    assert.equal(g.spotOf("A"), "M1")
  })
})

describe("level 4", () => {
  test("stays of 15 minutes or less are free", () => {
    const g = new ParkingGarage({ small: 3, medium: 0, large: 0 })
    g.enter(0, "A", "small")
    g.enter(0, "B", "small")
    g.enter(0, "C", "small")
    assert.equal(g.exit(0, "A"), 0)
    assert.equal(g.exit(900, "B"), 0)
    assert.equal(g.exit(901, "C"), 100)
  })

  test("each 24h block is capped at 10 hours", () => {
    const g = new ParkingGarage({ small: 5, medium: 0, large: 1 })
    for (const p of ["A", "B", "C", "D", "E"]) g.enter(0, p, "small")
    g.enter(0, "BUS", "large")
    assert.equal(g.exit(9 * HOUR + 1, "A"), 1000)
    assert.equal(g.exit(11 * HOUR, "B"), 1000)
    assert.equal(g.exit(24 * HOUR, "C"), 1000)
    assert.equal(g.exit(25 * HOUR, "D"), 1100)
    assert.equal(g.exit(48 * HOUR + 1800, "E"), 2100)
    assert.equal(g.exit(30 * HOUR, "BUS"), 3000 + 1800)
  })

  test("revenue sums fees by exit time in [from, to)", () => {
    const g = new ParkingGarage({ small: 3, medium: 0, large: 0 })
    g.enter(0, "A", "small")
    g.enter(0, "B", "small")
    g.enter(0, "C", "small")
    g.exit(HOUR, "A") // 100
    g.exit(2 * HOUR, "B") // 200
    g.exit(3 * HOUR, "C") // 300
    assert.equal(g.revenue(0, 10 * HOUR), 600)
    assert.equal(g.revenue(HOUR, 3 * HOUR), 300)
    assert.equal(g.revenue(2 * HOUR, 2 * HOUR + 1), 200)
    assert.equal(g.revenue(4 * HOUR, 5 * HOUR), 0)
  })

  test("topCustomers totals every visit, ties by plate", () => {
    const g = new ParkingGarage({ small: 3, medium: 1, large: 0 })
    g.enter(0, "ZED", "small")
    g.enter(0, "ABE", "small")
    g.enter(0, "MAX", "medium")
    g.enter(0, "QUICK", "small")
    g.exit(HOUR, "ZED") // 100
    g.exit(2 * HOUR, "ABE") // 200
    g.exit(HOUR, "MAX") // 200
    g.exit(60, "QUICK") // 0
    g.enter(3 * HOUR, "ZED", "small")
    g.exit(4 * HOUR, "ZED") // +100
    assert.deepEqual(g.topCustomers(2), ["ABE(200)", "MAX(200)"])
    assert.deepEqual(g.topCustomers(10), ["ABE(200)", "MAX(200)", "ZED(200)", "QUICK(0)"])
    assert.deepEqual(g.topCustomers(0), [])
  })

  test("vehicles still inside are not in the reports", () => {
    const g = new ParkingGarage({ small: 2, medium: 0, large: 0 })
    g.enter(0, "A", "small")
    g.enter(0, "B", "small")
    g.exit(HOUR, "A")
    assert.deepEqual(g.topCustomers(5), ["A(100)"])
    assert.equal(g.revenue(0, 100 * HOUR), 100)
  })
})
