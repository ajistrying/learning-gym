// Order notifications: when an order is placed, email a receipt; once a day, email a digest.

export type Order = { id: string; email: string; totalCents: number }

export class OrderEvents {
  #handlers: Array<(order: Order) => void> = []

  subscribe(handler: (order: Order) => void): void {
    this.#handlers.push(handler)
  }

  publish(order: Order): void {
    for (const handler of this.#handlers) handler(order)
  }
}

export class Outbox {
  readonly sent: Array<{ to: string; body: string }> = []

  send(to: string, body: string): void {
    this.sent.push({ to, body })
  }
}

export class MoneyFormatter {
  #symbol: string

  constructor(symbol: string) {
    this.#symbol = symbol
  }

  format(cents: number): string {
    const sign = cents < 0 ? "-" : ""
    return `${sign}${this.#symbol}${(Math.abs(cents) / 100).toFixed(2)}`
  }

  formatOrder(order: Order): string {
    return `${order.id}: ${this.format(order.totalCents)}`
  }
}

export class ReceiptMailer {
  #outbox: Outbox
  #money: MoneyFormatter
  #sentCount = 0

  constructor(outbox: Outbox, money: MoneyFormatter) {
    this.#outbox = outbox
    this.#money = money
  }

  get sentCount(): number {
    return this.#sentCount
  }

  onOrderPlaced(order: Order): void {
    this.#sentCount++
    this.#outbox.send(order.email, `Thanks! Receipt for ${this.#money.formatOrder(order)}`)
  }

  attach(events: OrderEvents): void {
    events.subscribe((order) => this.onOrderPlaced(order))
  }

  sendDigest(to: string, orders: Order[]): void {
    if (orders.length === 0) return
    const lines = orders.map((o) => this.#money.formatOrder(o))
    const total = orders.reduce((sum, o) => sum + o.totalCents, 0)
    this.#outbox.send(to, [...lines, `Total: ${this.#money.format(total)}`].join("\n"))
  }
}
