// TODO(refactor): hotel bookings. `checkIn, checkOut` travel together through every function, each
// one re-validates them, and `overlaps(aIn, aOut, bIn, bOut)` is one swapped argument away from a
// double booking. Introduce a `Stay` type and a single constructor (see lesson.md).

const DAY_MS = 24 * 60 * 60 * 1000

export function nights(checkIn: string, checkOut: string): number {
  const start = Date.parse(checkIn)
  const end = Date.parse(checkOut)
  if (Number.isNaN(start) || Number.isNaN(end)) throw new RangeError("invalid date")
  if (end <= start) throw new RangeError("check-out must be after check-in")
  return Math.round((end - start) / DAY_MS)
}

export function price(checkIn: string, checkOut: string, nightlyRate: number): number {
  const start = Date.parse(checkIn)
  const end = Date.parse(checkOut)
  if (Number.isNaN(start) || Number.isNaN(end)) throw new RangeError("invalid date")
  if (end <= start) throw new RangeError("check-out must be after check-in")
  const n = Math.round((end - start) / DAY_MS)
  return n >= 7 ? n * nightlyRate * 0.9 : n * nightlyRate
}

export function overlaps(aIn: string, aOut: string, bIn: string, bOut: string): boolean {
  return Date.parse(aIn) < Date.parse(bOut) && Date.parse(bIn) < Date.parse(aOut)
}
