const UNITS = [86_400_000, 3_600_000, 60_000, 1, 1000] // d, h, m, s, ms
// Each unit optional, at most once, in this order. "5ms" backtracks out of the m group correctly.
const PATTERN = /^(?:(\d+)d)?(?:(\d+)h)?(?:(\d+)m)?(?:(\d+)ms)?(?:(\d+)s)?$/

export function parseDuration(text: string): number {
  const m = PATTERN.exec(text)
  if (!text || !m) throw new RangeError(`invalid duration: ${JSON.stringify(text)}`)
  return UNITS.reduce((total, size, i) => total + Number(m[i + 1] ?? 0) * size, 0)
}
