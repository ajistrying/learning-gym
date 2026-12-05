// Shopping cart: line items, store-specific display options, totals and a receipt line.

export type LineItem = { sku: string; name: string; unitPriceCents?: number; quantity: number }

export type CartOptions = {
  currencySymbol?: string // "" for stores that print a currency code instead
  maxQuantity?: number // per line; 0 means this store is read-only (catalog mode)
  taxRatePercent?: number
}

type ResolvedOptions = Required<CartOptions>

export function resolveOptions(options: CartOptions = {}): ResolvedOptions {
  return {
    currencySymbol: options.currencySymbol ?? "$",
    maxQuantity: options.maxQuantity ?? 10,
    taxRatePercent: options.taxRatePercent ?? 0,
  }
}

export class Cart {
  readonly #items: LineItem[] = []
  readonly #options: ResolvedOptions

  constructor(options?: CartOptions) {
    this.#options = resolveOptions(options)
  }

  get items(): readonly LineItem[] {
    return this.#items
  }

  add(item: LineItem): void {
    if (item.unitPriceCents === undefined) throw new Error(`${item.sku} has no price`)
    const existing = this.#items.find((i) => i.sku === item.sku)
    const quantity = (existing?.quantity ?? 0) + item.quantity
    if (quantity > this.#options.maxQuantity) {
      throw new Error(`at most ${this.#options.maxQuantity} of ${item.sku}`)
    }
    if (existing) existing.quantity = quantity
    else this.#items.push({ ...item })
  }

  /** Remove a line; returns false if the SKU isn't in the cart. */
  remove(sku: string): boolean {
    const index = this.#items.findIndex((i) => i.sku === sku)
    if (index === -1) return false
    this.#items.splice(index, 1)
    return true
  }

  subtotalCents(): number {
    return this.#items.reduce((sum, i) => sum + (i.unitPriceCents ?? 0) * i.quantity, 0)
  }

  totalCents(): number {
    const subtotal = this.subtotalCents()
    return subtotal + Math.round((subtotal * this.#options.taxRatePercent) / 100)
  }

  receiptLine(): string {
    const cents = this.totalCents()
    return `Total: ${this.#options.currencySymbol}${(cents / 100).toFixed(2)}`
  }
}
