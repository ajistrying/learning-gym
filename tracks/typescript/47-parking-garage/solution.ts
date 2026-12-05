// Leveled problem: a parking garage with spot assignment, maintenance states and billing reports.

export type Size = "small" | "medium" | "large"
export type SpotState = "free" | "occupied" | "closed" | "closing"

const SIZES: readonly Size[] = ["small", "medium", "large"]
const RATE: Readonly<Record<Size, number>> = { small: 100, medium: 200, large: 300 } // cents per started hour
const PREFIX: Readonly<Record<Size, string>> = { small: "S", medium: "M", large: "L" }
const HOUR = 3600
const DAY = 24 * HOUR
const GRACE = 15 * 60
const DAILY_HOURS_CAP = 10

type Spot = { id: string; size: Size; state: SpotState }
type Parked = { spot: Spot; size: Size; since: number }
type Payment = { plate: string; at: number; fee: number }

const byText = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0)

/** The billing rule in one place: grace period, started hours, and a cap per 24h block. */
function fee(size: Size, seconds: number): number {
  if (seconds <= GRACE) return 0
  const days = Math.floor(seconds / DAY)
  const hours = Math.ceil((seconds % DAY) / HOUR)
  return (days * DAILY_HOURS_CAP + Math.min(hours, DAILY_HOURS_CAP)) * RATE[size]
}

export class ParkingGarage {
  private spots: Spot[] = [] // smallest size first, then by number: the order spots are handed out
  private parked = new Map<string, Parked>()
  private payments: Payment[] = []

  constructor(capacity: Readonly<Record<Size, number>>) {
    for (const size of SIZES) {
      for (let n = 1; n <= capacity[size]; n++) this.spots.push({ id: `${PREFIX[size]}${n}`, size, state: "free" })
    }
  }

  // ---- level 1 ----

  enter(timestamp: number, plate: string, size: Size): boolean {
    if (this.parked.has(plate)) return false
    const fits = SIZES.slice(SIZES.indexOf(size))
    const spot = this.spots.find((s) => s.state === "free" && fits.includes(s.size))
    if (!spot) return false
    spot.state = "occupied"
    this.parked.set(plate, { spot, size, since: timestamp })
    return true
  }

  exit(timestamp: number, plate: string): number | null {
    const car = this.parked.get(plate)
    if (!car) return null
    this.parked.delete(plate)
    car.spot.state = car.spot.state === "closing" ? "closed" : "free"
    const amount = fee(car.size, timestamp - car.since)
    this.payments.push({ plate, at: timestamp, fee: amount })
    return amount
  }

  free(size: Size): number {
    return this.spots.filter((s) => s.size === size && s.state === "free").length
  }

  // ---- level 2 ----

  spotOf(plate: string): string | null {
    return this.parked.get(plate)?.spot.id ?? null
  }

  // ---- level 3 ----

  private transition(spotId: string, from: Partial<Record<SpotState, SpotState>>): boolean {
    const spot = this.spots.find((s) => s.id === spotId)
    const next = spot && from[spot.state]
    if (!spot || !next) return false
    spot.state = next
    return true
  }

  closeSpot(timestamp: number, spotId: string): boolean {
    return this.transition(spotId, { free: "closed", occupied: "closing" })
  }

  openSpot(timestamp: number, spotId: string): boolean {
    return this.transition(spotId, { closed: "free", closing: "occupied" })
  }

  spotState(spotId: string): SpotState | null {
    return this.spots.find((s) => s.id === spotId)?.state ?? null
  }

  // ---- level 4 ----

  revenue(from: number, to: number): number {
    return this.payments.filter((p) => p.at >= from && p.at < to).reduce((sum, p) => sum + p.fee, 0)
  }

  topCustomers(k: number): string[] {
    const totals = new Map<string, number>()
    for (const p of this.payments) totals.set(p.plate, (totals.get(p.plate) ?? 0) + p.fee)
    return [...totals]
      .sort(([pa, a], [pb, b]) => b - a || byText(pa, pb))
      .slice(0, k)
      .map(([plate, total]) => `${plate}(${total})`)
  }
}
