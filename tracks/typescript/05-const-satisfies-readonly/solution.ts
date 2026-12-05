export const ROLES = ["admin", "editor", "viewer"] as const
export type Role = (typeof ROLES)[number]

export function isRole(value: string): value is Role {
  return (ROLES as readonly string[]).includes(value)
}

type Route = string | ((id: string) => string)
export const ROUTES = {
  home: "/",
  user: (id: string) => `/users/${id}`,
  order: (id: string) => `/orders/${id}`,
} satisfies Record<string, Route>

export type Item = { readonly sku: string; readonly qty: number }
export type Cart = { readonly items: readonly Item[] }

export function addItem(cart: Cart, item: Item): Cart {
  const existing = cart.items.find((i) => i.sku === item.sku)
  if (!existing) return { items: [...cart.items, item] }
  return { items: cart.items.map((i) => (i.sku === item.sku ? { ...i, qty: i.qty + item.qty } : i)) }
}
