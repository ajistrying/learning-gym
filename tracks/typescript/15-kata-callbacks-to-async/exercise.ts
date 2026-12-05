// Legacy Node-style code: every async step takes a callback `(err, value) => void`.
export type Callback<T> = (err: Error | null, value?: T) => void

export type User = { id: string; name: string; segment: string }
export type Order = { id: string; total: number }
export type Dashboard = { name: string; orderCount: number; recommendations: string[] }

export type CallbackApi = {
  getUser(id: string, cb: Callback<User>): void
  getOrders(userId: string, cb: Callback<Order[]>): void
  getRecommendations(segment: string, cb: Callback<string[]>): void
}

// Callback pyramid. Note: orders and recommendations don't depend on each other, yet they run
// one after the other. And every level repeats the same error-forwarding boilerplate.
export function loadDashboard(userId: string, api: CallbackApi, done: Callback<Dashboard>): void {
  api.getUser(userId, (err, user) => {
    if (err || !user) return done(err ?? new Error("no user"))
    api.getOrders(user.id, (err2, orders) => {
      if (err2 || !orders) return done(err2 ?? new Error("no orders"))
      api.getRecommendations(user.segment, (err3, recs) => {
        if (err3 || !recs) return done(err3 ?? new Error("no recommendations"))
        done(null, { name: user.name, orderCount: orders.length, recommendations: recs.slice(0, 3) })
      })
    })
  })
}

export function promisify(fn: Function): Function {
  throw new Error("not implemented")
}

export function mapLimit(items: unknown[], limit: number, fn: Function): Promise<unknown[]> {
  throw new Error("not implemented")
}
