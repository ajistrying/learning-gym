// TODO(refactor): the grocery cart "returns" a cart, but really it edits the one you passed in.
// The UI keeps the previous cart for undo, and undo shows the new items too. Worse, every
// emptyCart() shares one items array. Make every update return a new cart and leave the input
// untouched (see lesson.md).

export type Line = { sku: string; name: string; priceCents: number; qty: number }
export type Cart = { lines: Line[]; coupon: string | null }

const EMPTY: Cart = { lines: [], coupon: null }

export function emptyCart(): Cart {
  return EMPTY
}

export function addItem(cart: Cart, item: Omit<Line, "qty">, qty = 1): Cart {
  const existing = cart.lines.find((l) => l.sku === item.sku)
  if (existing) existing.qty += qty
  else cart.lines.push({ ...item, qty })
  return cart
}

export function removeItem(cart: Cart, sku: string): Cart {
  const i = cart.lines.findIndex((l) => l.sku === sku)
  if (i >= 0) cart.lines.splice(i, 1)
  return cart
}

export function applyCoupon(cart: Cart, code: string): Cart {
  cart.coupon = code.toUpperCase()
  return cart
}

export function totalCents(cart: Cart): number {
  let total = 0
  for (const l of cart.lines) total += l.priceCents * l.qty
  return cart.coupon === "SAVE10" ? Math.round(total * 0.9) : total
}
