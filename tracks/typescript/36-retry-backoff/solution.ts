export class TimeoutError extends Error {
  name = "TimeoutError"
}

export type Sleep = (ms: number, signal: AbortSignal) => Promise<void>

export type RetryOptions = {
  retries: number
  baseMs: number
  maxMs?: number
  jitter?: (delayMs: number) => number
  sleep?: Sleep
  shouldRetry?: (error: unknown, attempt: number) => boolean
  timeoutMs?: number
  signal?: AbortSignal
}

/** Delay before retry number `retry` (1-based): base, 2x base, 4x base, ... capped at maxMs. */
export function backoffDelay(retry: number, baseMs: number, maxMs = Infinity): number {
  return Math.min(maxMs, baseMs * 2 ** (retry - 1))
}

export const defaultSleep: Sleep = (ms, signal) =>
  new Promise((resolve, reject) => {
    if (signal.aborted) return reject(signal.reason)
    const onAbort = () => {
      clearTimeout(timer)
      reject(signal.reason)
    }
    const timer = setTimeout(() => {
      signal.removeEventListener("abort", onAbort)
      resolve()
    }, ms)
    signal.addEventListener("abort", onAbort, { once: true })
  })

/** Rejects with the signal's reason once it aborts. */
function aborted(signal: AbortSignal): Promise<never> {
  return new Promise((_, reject) => {
    if (signal.aborted) return reject(signal.reason)
    signal.addEventListener("abort", () => reject(signal.reason), { once: true })
  })
}

export async function retry<T>(
  fn: (attempt: number, signal: AbortSignal) => Promise<T>,
  options: RetryOptions,
): Promise<T> {
  const {
    retries,
    baseMs,
    maxMs = Infinity,
    jitter = (delay) => Math.random() * delay, // "full jitter"
    sleep = defaultSleep,
    shouldRetry = () => true,
    timeoutMs,
    signal = new AbortController().signal,
  } = options
  if (!Number.isInteger(retries) || retries < 0) throw new RangeError(`retries must be an integer >= 0, got ${retries}`)

  for (let attempt = 1; ; attempt++) {
    signal.throwIfAborted()
    try {
      return await runAttempt(fn, attempt, signal, timeoutMs, sleep)
    } catch (error) {
      if (signal.aborted) throw signal.reason
      if (attempt > retries || !shouldRetry(error, attempt)) throw error
    }
    await sleep(jitter(backoffDelay(attempt, baseMs, maxMs)), signal)
  }
}

async function runAttempt<T>(
  fn: (attempt: number, signal: AbortSignal) => Promise<T>,
  attempt: number,
  outer: AbortSignal,
  timeoutMs: number | undefined,
  sleep: Sleep,
): Promise<T> {
  // One signal per attempt: aborts when the caller aborts, or when this attempt is over (won, failed,
  // timed out). That stops the timeout's timer and tells `fn` to drop its work.
  const finished = new AbortController()
  const signal = AbortSignal.any([outer, finished.signal])
  const racers: Promise<T>[] = [fn(attempt, signal), aborted(signal)]
  if (timeoutMs !== undefined) {
    racers.push(
      sleep(timeoutMs, signal).then(() => {
        throw new TimeoutError(`attempt ${attempt} timed out after ${timeoutMs}ms`)
      }),
    )
  }
  try {
    // The losers settle later; Promise.race already subscribed to them, so no unhandled rejections.
    return await Promise.race(racers)
  } finally {
    finished.abort()
  }
}
