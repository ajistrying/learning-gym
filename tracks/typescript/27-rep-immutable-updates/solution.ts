export type Line = { readonly sku: string; readonly name: string; readonly priceCents: number; readonly qty: number }
export type Cart = { readonly lines: readonly Line[]; readonly coupon: string | null }

export function emptyCart(): Cart {
  return { lines: [], coupon: null }
}

export function addItem(cart: Cart, item: Omit<Line, "qty">, qty = 1): Cart {
  const exists = cart.lines.some((l) => l.sku === item.sku)
  const lines = exists
    ? cart.lines.map((l) => (l.sku === item.sku ? { ...l, qty: l.qty + qty } : l))
    : [...cart.lines, { ...item, qty }]
  return { ...cart, lines }
}

export function removeItem(cart: Cart, sku: string): Cart {
  return { ...cart, lines: cart.lines.filter((l) => l.sku !== sku) }
}

export function setQuantity(cart: Cart, sku: string, qty: number): Cart {
  if (qty <= 0) return removeItem(cart, sku)
  return { ...cart, lines: cart.lines.map((l) => (l.sku === sku ? { ...l, qty } : l)) }
}

export function applyCoupon(cart: Cart, code: string): Cart {
  return { ...cart, coupon: code.toUpperCase() }
}

export function totalCents(cart: Cart): number {
  const total = cart.lines.reduce((sum, l) => sum + l.priceCents * l.qty, 0)
  return cart.coupon === "SAVE10" ? Math.round(total * 0.9) : total
}
