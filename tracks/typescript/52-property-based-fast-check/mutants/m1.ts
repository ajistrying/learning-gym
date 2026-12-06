/** Money formatting for a checkout page. Read-only: you write property tests for it in exercise.ts. */

/**
 * Format a whole number of cents as US dollars.
 *
 *   formatCents(123456)  === "$1,234.56"
 *   formatCents(-5)      === "-$0.05"
 *   formatCents(0)       === "$0.00"
 *
 * - Thousands are separated by commas; there are always exactly two digits after the point.
 * - Negative amounts start with "-" before the "$".
 * - Throws RangeError unless `cents` is a safe integer (no fractions, NaN or Infinity).
 */
export function formatCents(cents: number): string {
  if (!Number.isSafeInteger(cents)) throw new RangeError(`not a whole number of cents: ${cents}`)
  const whole = Math.trunc(cents / 100)
  const sign = whole < 0 ? "-" : ""
  const abs = Math.abs(cents)
  const dollars = Math.floor(abs / 100).toString().replace(/\B(?=(\d{3})+(?!\d))/g, ",")
  const rest = (abs % 100).toString().padStart(2, "0")
  return `${sign}$${dollars}.${rest}`
}

/**
 * The inverse of formatCents: parseCents("-$1,234.56") === -123456.
 *
 * Accepts exactly the strings formatCents produces (commas included, two decimals, no spaces)
 * and throws RangeError on anything else, e.g. "$1234.56", "$1.5", "1.50" or "$ 1.50".
 */
export function parseCents(text: string): number {
  const m = /^(-?)\$(\d{1,3}(?:,\d{3})*)\.(\d{2})$/.exec(text)
  if (!m) throw new RangeError(`not a formatted amount: ${JSON.stringify(text)}`)
  const value = Number(m[2]!.replaceAll(",", "")) * 100 + Number(m[3])
  return m[1] ? -value : value
}
