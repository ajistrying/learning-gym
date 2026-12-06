// Shopping cart pricing. Read-only: you write tests for this in exercise.ts.
// All money is integer cents.

export type Item = { sku: string; priceCents: number; qty: number }

export const FREE_SHIPPING_FROM = 5000
export const SHIPPING_FEE = 499

/** Shipping for a (discounted) subtotal: 0 for an empty cart, free from 5000 upwards, otherwise 499. */
export function shippingCents(subtotal: number): number {
  if (subtotal === 0) return 0
  return subtotal >= FREE_SHIPPING_FROM ? 0 : SHIPPING_FEE
}

/**
 * Discount for a coupon code.
 * - no code: 0
 * - "SAVE10": 10% of the subtotal, rounded DOWN to whole cents, only when the subtotal is at least 2000
 * - anything else: throws Error("unknown coupon: <code>")
 */
export function discountCents(subtotal: number, code?: string): number {
  if (code === undefined) return 0
  if (code !== "SAVE10") throw new Error(`unknown coupon: ${code}`)
  return subtotal >= 2000 ? Math.floor(subtotal / 10) : 0
}

export class Cart {
  #items: Item[] = []

  /** qty must be an integer >= 1 and priceCents an integer >= 0, otherwise RangeError. */
  add(item: Item): void {
    if (!Number.isInteger(item.qty) || item.qty < 1) throw new RangeError(`bad qty: ${item.qty}`)
    if (!Number.isInteger(item.priceCents) || item.priceCents < 0) throw new RangeError(`bad price: ${item.priceCents}`)
    this.#items.push({ ...item })
  }

  get subtotal(): number {
    return this.#items.reduce((sum, i) => sum + i.priceCents * i.qty, 0)
  }

  /** subtotal - discount + shipping, where shipping is charged on the DISCOUNTED subtotal. */
  total(code?: string): number {
    const discounted = this.subtotal - discountCents(this.subtotal, code)
    return discounted + shippingCents(this.subtotal)
  }
}
