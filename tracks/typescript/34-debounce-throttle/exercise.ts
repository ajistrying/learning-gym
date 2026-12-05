export type TimingOptions = { leading?: boolean; trailing?: boolean }
export type Cancelable<A extends unknown[]> = ((...args: A) => void) & { cancel(): void }

export function debounce<A extends unknown[]>(
  fn: (...args: A) => void,
  waitMs: number,
  options: TimingOptions = {},
): Cancelable<A> {
  throw new Error("not implemented")
}

export function throttle<A extends unknown[]>(
  fn: (...args: A) => void,
  waitMs: number,
  options: TimingOptions = {},
): Cancelable<A> {
  throw new Error("not implemented")
}
