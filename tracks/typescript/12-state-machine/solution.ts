type Items = readonly string[]
export type Draft = { status: "draft"; items: Items }
export type Placed = { status: "placed"; items: Items; placedAt: Date }
export type Paid = { status: "paid"; items: Items; placedAt: Date; paymentId: string }
export type Shipped = { status: "shipped"; items: Items; placedAt: Date; paymentId: string; trackingNo: string }
export type Cancelled = { status: "cancelled"; items: Items; reason: string }
export type Order = Draft | Placed | Paid | Shipped | Cancelled

export function newOrder(): Draft {
  return { status: "draft", items: [] }
}

export function addItem(order: Draft, item: string): Draft {
  return { ...order, items: [...order.items, item] }
}

export function place(order: Draft, at: Date): Placed {
  if (order.items.length === 0) throw new Error("cannot place an empty order")
  return { status: "placed", items: order.items, placedAt: at }
}

export function pay(order: Placed, paymentId: string): Paid {
  return { ...order, status: "paid", paymentId }
}

export function ship(order: Paid, trackingNo: string): Shipped {
  return { ...order, status: "shipped", trackingNo }
}

export function cancel(order: Draft | Placed, reason: string): Cancelled {
  return { status: "cancelled", items: order.items, reason }
}

export function describe(order: Order): string {
  switch (order.status) {
    case "draft":
      return `draft (${order.items.length} items)`
    case "placed":
      return `placed ${order.placedAt.toISOString().slice(0, 10)} (${order.items.length} items)`
    case "paid":
      return `paid ${order.paymentId}`
    case "shipped":
      return `shipped ${order.trackingNo}`
    case "cancelled":
      return `cancelled: ${order.reason}`
    default: {
      const unreachable: never = order
      throw new Error(`unknown order ${JSON.stringify(unreachable)}`)
    }
  }
}
