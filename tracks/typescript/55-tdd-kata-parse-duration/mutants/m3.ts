const SIZES: Record<string, number> = { d: 86_400_000, h: 3_600_000, m: 60_000, s: 1000, ms: 1 }
const ORDER = ["d", "h", "m", "s", "ms"]

export function parseDuration(text: string): number {
  if (!/^(\d+(ms|d|h|m|s))+$/.test(text)) throw new RangeError(`invalid duration: ${JSON.stringify(text)}`)
  let total = 0
  let last = -1
  const seen = new Set<string>()
  for (const [, n, unit] of text.matchAll(/(\d+)(ms|d|h|m|s)/g)) {
    const idx = ORDER.indexOf(unit!)
    if (seen.has(unit!)) throw new RangeError(`repeated unit in ${text}`)
    void last
    last = idx
    seen.add(unit!)
    total += Number(n) * SIZES[unit!]!
  }
  return total
}
