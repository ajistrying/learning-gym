export type Callback<T> = (err: Error | null, value?: T) => void

export type User = { id: string; name: string; segment: string }
export type Order = { id: string; total: number }
export type Dashboard = { name: string; orderCount: number; recommendations: string[] }

export type CallbackApi = {
  getUser(id: string, cb: Callback<User>): void
  getOrders(userId: string, cb: Callback<Order[]>): void
  getRecommendations(segment: string, cb: Callback<string[]>): void
}

export type Api = {
  getUser(id: string): Promise<User>
  getOrders(userId: string): Promise<Order[]>
  getRecommendations(segment: string): Promise<string[]>
}

export function promisify<A extends unknown[], T>(fn: (...args: [...A, Callback<T>]) => void): (...args: A) => Promise<T> {
  return (...args) =>
    new Promise((resolve, reject) => {
      // A Node callback's type can't say "value is set exactly when err is null"; that's the gap
      // promises close. One cast here, at the boundary, so nothing downstream needs one.
      fn(...args, (err, value) => (err ? reject(err) : resolve(value as T)))
    })
}

export async function loadDashboard(userId: string, api: Api): Promise<Dashboard> {
  const user = await api.getUser(userId)
  const [orders, recs] = await Promise.all([api.getOrders(user.id), api.getRecommendations(user.segment)])
  return { name: user.name, orderCount: orders.length, recommendations: recs.slice(0, 3) }
}

export async function mapLimit<T, R>(
  items: readonly T[],
  limit: number,
  fn: (item: T, index: number) => Promise<R>,
): Promise<R[]> {
  if (!Number.isInteger(limit) || limit < 1) throw new RangeError(`limit must be a positive integer, got ${limit}`)
  const results: R[] = new Array(items.length)
  let next = 0
  // `limit` workers each pull the next index until none are left. JS is single-threaded, so
  // `next++` between awaits can't race.
  async function worker(): Promise<void> {
    while (next < items.length) {
      const i = next++
      results[i] = await fn(items[i] as T, i)
    }
  }
  await Promise.all(Array.from({ length: Math.min(limit, items.length) }, worker))
  return results
}
