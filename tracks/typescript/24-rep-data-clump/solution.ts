const DAY_MS = 24 * 60 * 60 * 1000

export type Stay = { readonly checkIn: string; readonly checkOut: string }

export function stay(checkIn: string, checkOut: string): Stay {
  const start = Date.parse(checkIn)
  const end = Date.parse(checkOut)
  if (Number.isNaN(start) || Number.isNaN(end)) throw new RangeError("invalid date")
  if (end <= start) throw new RangeError("check-out must be after check-in")
  return { checkIn, checkOut }
}

export function nights(s: Stay): number {
  return Math.round((Date.parse(s.checkOut) - Date.parse(s.checkIn)) / DAY_MS)
}

export function price(s: Stay, nightlyRate: number): number {
  const n = nights(s)
  return n >= 7 ? n * nightlyRate * 0.9 : n * nightlyRate
}

export function overlaps(a: Stay, b: Stay): boolean {
  return Date.parse(a.checkIn) < Date.parse(b.checkOut) && Date.parse(b.checkIn) < Date.parse(a.checkOut)
}

export function isAvailable(requested: Stay, booked: readonly Stay[]): boolean {
  return !booked.some((b) => overlaps(requested, b))
}
