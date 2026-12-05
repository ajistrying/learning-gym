type Listener<T> = (payload: T) => void

export class Emitter<Events extends object> {
  // One map holds every event's listeners, so its value type can't be per-key. Each entry is only
  // ever written by `on<K>` and read by `emit<K>` with the same K, which keeps the cast below sound.
  readonly #listeners = new Map<keyof Events, Set<Listener<never>>>()

  on<K extends keyof Events>(event: K, listener: Listener<Events[K]>): () => void {
    let set = this.#listeners.get(event)
    if (!set) this.#listeners.set(event, (set = new Set()))
    // Wrap so the same function can be registered twice and unsubscribed independently.
    const entry: Listener<Events[K]> = (payload) => listener(payload)
    set.add(entry)
    return () => {
      set.delete(entry)
    }
  }

  once<K extends keyof Events>(event: K, listener: Listener<Events[K]>): () => void {
    const off = this.on(event, (payload) => {
      off()
      listener(payload)
    })
    return off
  }

  emit<K extends keyof Events>(event: K, payload: Events[K]): void {
    const set = this.#listeners.get(event)
    if (!set) return
    for (const listener of [...set] as Listener<Events[K]>[]) listener(payload)
  }

  listenerCount(event: keyof Events): number {
    return this.#listeners.get(event)?.size ?? 0
  }
}
