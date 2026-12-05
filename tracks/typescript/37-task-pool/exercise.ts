export type AddOptions = { priority?: number }

export class TaskPool {
  constructor(options: { concurrency: number }) {
    throw new Error("not implemented")
  }

  /** Tasks waiting to start. */
  get size(): number {
    throw new Error("not implemented")
  }

  /** Tasks running now. */
  get pending(): number {
    throw new Error("not implemented")
  }

  add<T>(task: () => Promise<T>, options: AddOptions = {}): Promise<T> {
    throw new Error("not implemented")
  }

  onIdle(): Promise<void> {
    throw new Error("not implemented")
  }
}
