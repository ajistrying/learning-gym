export type AddOptions = { priority?: number }

type Job = { priority: number; start: () => void }

export class TaskPool {
  readonly #concurrency: number
  readonly #queue: Job[] = [] // highest priority first; FIFO within a priority
  #running = 0
  #idleWaiters: Array<() => void> = []

  constructor({ concurrency }: { concurrency: number }) {
    if (!Number.isInteger(concurrency) || concurrency < 1) {
      throw new RangeError(`concurrency must be an integer >= 1, got ${concurrency}`)
    }
    this.#concurrency = concurrency
  }

  /** Tasks waiting to start. */
  get size(): number {
    return this.#queue.length
  }

  /** Tasks running now. */
  get pending(): number {
    return this.#running
  }

  add<T>(task: () => Promise<T>, { priority = 0 }: AddOptions = {}): Promise<T> {
    return new Promise<T>((resolve, reject) => {
      const start = () => {
        this.#running++
        // Promise.resolve().then(task) also turns a synchronous throw into a rejection.
        Promise.resolve()
          .then(task)
          .then(resolve, reject)
          .finally(() => {
            this.#running--
            this.#drain()
          })
      }
      // shortcut: O(n) sorted insert; use a binary heap (plus a sequence number for FIFO) for huge queues.
      const at = this.#queue.findIndex((job) => job.priority < priority)
      this.#queue.splice(at === -1 ? this.#queue.length : at, 0, { priority, start })
      this.#drain()
    })
  }

  onIdle(): Promise<void> {
    if (this.#isIdle()) return Promise.resolve()
    return new Promise((resolve) => this.#idleWaiters.push(resolve))
  }

  #isIdle(): boolean {
    return this.#running === 0 && this.#queue.length === 0
  }

  #drain(): void {
    while (this.#running < this.#concurrency) {
      const job = this.#queue.shift()
      if (!job) break
      job.start()
    }
    if (this.#isIdle()) {
      const waiters = this.#idleWaiters
      this.#idleWaiters = []
      for (const resolve of waiters) resolve()
    }
  }
}
