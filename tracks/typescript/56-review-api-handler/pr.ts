// PR #212: orders API: bulk create + list with customer names (generated with an AI assistant)
// Read-only: this is the change under review. Comment on it in exercise.ts.

// Minimal stand-ins for the HTTP framework and the database client the service already uses.
export type Req = { params: Record<string, string>; query: Record<string, string | undefined>; body: any }
export type Res = { status(code: number): Res; json(body: unknown): void }

export type OrderRow = { id: string; customer_id: string; items: string; total_cents: number; created_at: string }
export type CustomerRow = { id: string; name: string; email: string; password_hash: string }

export interface Db {
  orders: {
    insert(row: OrderRow): Promise<void>
    findById(id: string): Promise<OrderRow | undefined>
  }
  customers: { findById(id: string): Promise<CustomerRow | undefined> }
  raw(sql: string, params?: unknown[]): Promise<any[]>
}

export interface Prices {
  priceOf(sku: string): Promise<number>
}

const PAGE_SIZE = 50

// POST /orders  { customerId, items: [{ sku, qty }] }
export function createOrder(db: Db, prices: Prices) {
  return async (req: Req, res: Res) => {
    try {
      const { customerId, items } = req.body
      console.log("createOrder body", JSON.stringify(req.body))

      let total = 0
      for (const item of items) {
        total += (await prices.priceOf(item.sku)) * item.qty
      }

      const order: OrderRow = {
        id: crypto.randomUUID(),
        customer_id: customerId,
        items: JSON.stringify(items),
        total_cents: total,
        created_at: new Date().toISOString(),
      }
      db.orders.insert(order)

      res.status(200).json({ id: order.id, total })
    } catch (err: any) {
      res.status(500).json({ error: err.message, stack: err.stack })
    }
  }
}

// GET /orders/:id
export function getOrder(db: Db) {
  return async (req: Req, res: Res) => {
    const row = await db.orders.findById(req.params.id ?? "")
    if (!row) {
      res.status(200).json({ error: "order not found" })
      return
    }
    res.status(200).json(toDto(row))
  }
}

// GET /orders?sort=created_at&page=2   -> orders with the customer's name
export function listOrders(db: Db) {
  return async (req: Req, res: Res) => {
    try {
      const sort = req.query.sort ?? "created_at"
      const page = Number(req.query.page ?? 1)
      const rows: OrderRow[] = await db.raw(
        `SELECT * FROM orders ORDER BY ${sort} DESC LIMIT ${PAGE_SIZE} OFFSET ${(page - 1) * PAGE_SIZE}`,
      )

      const result = []
      for (const row of rows) {
        const customer = await db.customers.findById(row.customer_id)
        result.push({ ...toDto(row), customerName: customer?.name })
      }
      res.status(200).json(result)
    } catch (err: any) {
      res.status(500).json({ error: err.message, stack: err.stack })
    }
  }
}

function toDto(row: any): any {
  return {
    id: row.id,
    customerId: row.customer_id,
    items: JSON.parse(row.items),
    total: row.total_cents,
    createdAt: row.created_at,
  }
}

// function legacyTotal(items) {
//   return items.reduce((s, i) => s + i.price * i.qty, 0)
// }
