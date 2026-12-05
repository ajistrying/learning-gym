export interface Clock {
  now(): number
}

export type MemoOptions<A extends unknown[]> = {
  ttlMs: number
  clock?: Clock
  key?: (...args: A) => string
}

export type Memoized<A extends unknown[], T> = ((...args: A) => Promise<T>) & { clear(): void }

export function memoizeAsync<A extends unknown[], T>(
  fn: (...args: A) => Promise<T>,
  options: MemoOptions<A>,
): Memoized<A, T> {
  throw new Error("not implemented")
}
