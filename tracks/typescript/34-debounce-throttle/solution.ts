export type TimingOptions = { leading?: boolean; trailing?: boolean }
export type Cancelable<A extends unknown[]> = ((...args: A) => void) & { cancel(): void }

export function debounce<A extends unknown[]>(
  fn: (...args: A) => void,
  waitMs: number,
  { leading = false, trailing = true }: TimingOptions = {},
): Cancelable<A> {
  let timer: ReturnType<typeof setTimeout> | undefined
  let pending: A | undefined // args of the latest call that hasn't been delivered yet

  const debounced = (...args: A) => {
    if (timer === undefined && leading) fn(...args)
    else pending = args
    clearTimeout(timer) // every call restarts the quiet period
    timer = setTimeout(() => {
      timer = undefined
      const args = pending
      pending = undefined
      if (trailing && args) fn(...args)
    }, waitMs)
  }
  const cancel = () => {
    clearTimeout(timer)
    timer = undefined
    pending = undefined
  }
  return Object.assign(debounced, { cancel })
}

export function throttle<A extends unknown[]>(
  fn: (...args: A) => void,
  waitMs: number,
  { leading = true, trailing = true }: TimingOptions = {},
): Cancelable<A> {
  let timer: ReturnType<typeof setTimeout> | undefined
  let pending: A | undefined

  // A window is "open" while the timer runs. Calls inside it only update `pending`.
  const openWindow = () => {
    timer = setTimeout(() => {
      timer = undefined
      const args = pending
      pending = undefined
      if (trailing && args) {
        fn(...args)
        openWindow() // the trailing call counts too: the next one must wait a full window
      }
    }, waitMs)
  }
  const throttled = (...args: A) => {
    if (timer !== undefined) {
      pending = args
      return
    }
    if (leading) fn(...args)
    else pending = args
    openWindow()
  }
  const cancel = () => {
    clearTimeout(timer)
    timer = undefined
    pending = undefined
  }
  return Object.assign(throttled, { cancel })
}
