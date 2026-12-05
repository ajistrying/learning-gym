// Three spots where types are wider (or more mutable) than the values. Tighten each (see lesson.md).

export const ROLES = ["admin", "editor", "viewer"]
export type Role = string

export function isRole(value: string): boolean {
  throw new Error("not implemented")
}

type Route = string | ((id: string) => string)
export const ROUTES: Record<string, Route> = {
  home: "/",
  user: (id: string) => `/users/${id}`,
  order: (id: string) => `/orders/${id}`,
}

export type Item = { sku: string; qty: number }
export type Cart = { items: Item[] }

export function addItem(cart: Cart, item: Item): Cart {
  throw new Error("not implemented")
}
