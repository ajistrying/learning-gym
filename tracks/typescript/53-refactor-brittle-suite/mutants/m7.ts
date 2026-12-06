/** Supermarket checkout. Read-only: exercise.ts holds the test suite you're fixing. */

export interface PriceList {
  /** Unit price in cents, or undefined for an unknown SKU. Prices don't change during a checkout. */
  priceOf(sku: string): number | undefined
}

export type ReceiptLine = { sku: string; qty: number; unitPrice: number; lineTotal: number }
export type Receipt = { lines: ReceiptLine[]; subtotal: number; discount: number; total: number }

/**
 * - `scan(sku, qty = 1)` adds `qty` items. `qty` must be a positive integer, and the SKU must have a
 *   price; otherwise it throws a RangeError and the cart is unchanged. Scanning a SKU that is already
 *   in the cart adds to its line; lines stay in the order each SKU was first scanned.
 * - `remove(sku)` takes ONE item of that SKU off; the line disappears when its qty reaches 0.
 *   RangeError if the SKU isn't in the cart.
 * - `receipt()`: `lineTotal = qty * unitPrice`, `subtotal` is their sum, `discount` is 10% of the
 *   subtotal rounded down when the subtotal is at least 10_000 cents ($100) and 0 below that,
 *   `total = subtotal - discount`.
 */
export class Checkout {
  readonly lines: { sku: string; qty: number }[] = []
  readonly #prices: PriceList

  constructor(prices: PriceList) {
    this.#prices = prices
  }

  scan(sku: string, qty = 1): void {
    if (!Number.isInteger(qty) || qty < 1) throw new RangeError(`Invalid quantity ${qty} for ${sku}`)
    if (this.#prices.priceOf(sku) === undefined) throw new RangeError(`Unknown SKU: ${sku}`)
    const line = this.lines.find((l) => l.sku === sku)
    if (line) this.lines.splice(this.lines.indexOf(line), 1)
    this.lines.push({ sku, qty: (line?.qty ?? 0) + qty })
  }

  remove(sku: string): void {
    const i = this.lines.findIndex((l) => l.sku === sku)
    const line = this.lines[i]
    if (!line) throw new RangeError(`SKU not in cart: ${sku}`)
    line.qty -= 1
    if (line.qty === 0) this.lines.splice(i, 1)
  }

  unitPrice(sku: string): number {
    return this.#prices.priceOf(sku) ?? 0
  }

  computeSubtotal(): number {
    return this.lines.reduce((sum, l) => sum + l.qty * this.unitPrice(l.sku), 0)
  }

  computeDiscount(subtotal: number): number {
    return subtotal >= 10_000 ? Math.floor(subtotal / 10) : 0
  }

  receipt(): Receipt {
    const lines = this.lines.map((l) => {
      const unitPrice = this.unitPrice(l.sku)
      return { sku: l.sku, qty: l.qty, unitPrice, lineTotal: l.qty * unitPrice }
    })
    const subtotal = this.computeSubtotal()
    const discount = this.computeDiscount(subtotal)
    return { lines, subtotal, discount, total: subtotal - discount }
  }
}
