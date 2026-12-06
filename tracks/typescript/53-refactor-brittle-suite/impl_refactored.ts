/** The same Checkout after a refactor: identical behaviour, different internals. Read-only. */

export interface PriceList {
  /** Unit price in cents, or undefined for an unknown SKU. Prices don't change during a checkout. */
  priceOf(sku: string): number | undefined
}

export type ReceiptLine = { sku: string; qty: number; unitPrice: number; lineTotal: number }
export type Receipt = { lines: ReceiptLine[]; subtotal: number; discount: number; total: number }

const DISCOUNT_FROM = 10_000
const DISCOUNT_PERCENT = 10

export class Checkout {
  readonly #prices: PriceList
  // A Map iterates in insertion order, which is exactly "first scanned first".
  readonly #cart = new Map<string, { unitPrice: number; qty: number }>()

  constructor(prices: PriceList) {
    this.#prices = prices
  }

  scan(sku: string, qty = 1): void {
    if (!(Number.isInteger(qty) && qty > 0)) throw new RangeError("quantity must be a positive integer")
    const entry = this.#cart.get(sku)
    if (entry) {
      entry.qty += qty // price already known: no second lookup
      return
    }
    const unitPrice = this.#prices.priceOf(sku)
    if (unitPrice === undefined) throw new RangeError(`no price for "${sku}"`)
    this.#cart.set(sku, { unitPrice, qty })
  }

  remove(sku: string): void {
    const entry = this.#cart.get(sku)
    if (!entry) throw new RangeError(`"${sku}" is not in the cart`)
    if (--entry.qty === 0) this.#cart.delete(sku)
  }

  receipt(): Receipt {
    const lines = [...this.#cart].map(([sku, { unitPrice, qty }]) => ({ sku, qty, unitPrice, lineTotal: qty * unitPrice }))
    const subtotal = lines.reduce((sum, l) => sum + l.lineTotal, 0)
    const discount = subtotal >= DISCOUNT_FROM ? Math.floor((subtotal * DISCOUNT_PERCENT) / 100) : 0
    return { lines, subtotal, discount, total: subtotal - discount }
  }
}
