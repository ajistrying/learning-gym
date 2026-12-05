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

export function backoffDelay(retry: number, baseMs: number, maxMs = Infinity): number {
  throw new Error("not implemented")
}

export const defaultSleep: Sleep = (ms, signal) => {
  throw new Error("not implemented")
}

export async function retry<T>(
  fn: (attempt: number, signal: AbortSignal) => Promise<T>,
  options: RetryOptions,
): Promise<T> {
  throw new Error("not implemented")
}
