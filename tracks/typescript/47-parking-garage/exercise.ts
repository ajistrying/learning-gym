// Leveled problem: a parking garage with spot assignment, maintenance states and billing reports.
// Implement one level at a time (see lesson.md). Timestamps are in seconds; fees are in cents.

export type Size = "small" | "medium" | "large"
export type SpotState = "free" | "occupied" | "closed" | "closing"

export class ParkingGarage {
  /** Create `capacity.small` spots "S1".."Sn", then medium "M1".., then large "L1"... */
  constructor(capacity: Readonly<Record<Size, number>>) {
    throw new Error("not implemented")
  }

  // ---- level 1 ----

  /** Park a vehicle. False if that plate is already inside or no spot fits. */
  enter(timestamp: number, plate: string, size: Size): boolean {
    throw new Error("not implemented")
  }

  /** Remove a vehicle and return its fee in cents, or null if that plate isn't inside. */
  exit(timestamp: number, plate: string): number | null {
    throw new Error("not implemented")
  }

  /** Number of free spots of exactly this size. */
  free(size: Size): number {
    throw new Error("not implemented")
  }

  // ---- level 2 ----

  /** The spot id ("S1", "M3", ...) a parked plate occupies, or null. */
  spotOf(plate: string): string | null {
    throw new Error("not implemented")
  }

  // ---- level 3 ----

  /** Take a spot out of service: free -> closed, occupied -> closing. False otherwise. */
  closeSpot(timestamp: number, spotId: string): boolean {
    throw new Error("not implemented")
  }

  /** Put a spot back in service: closed -> free, closing -> occupied. False otherwise. */
  openSpot(timestamp: number, spotId: string): boolean {
    throw new Error("not implemented")
  }

  /** The spot's state, or null for an unknown spot. */
  spotState(spotId: string): SpotState | null {
    throw new Error("not implemented")
  }

  // ---- level 4 ----

  /** Total fees of exits with `from <= exit timestamp < to`. */
  revenue(from: number, to: number): number {
    throw new Error("not implemented")
  }

  /** Up to `k` plates as "plate(totalCents)" over all their exits, highest first, ties by plate ascending. */
  topCustomers(k: number): string[] {
    throw new Error("not implemented")
  }
}
