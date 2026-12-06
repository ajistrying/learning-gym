// PR #487: framework-free search store for the new typeahead (replaces the old jQuery widget)
// Read-only: this is the change under review. Comment on it in exercise.ts.

export type Hit = { id: string; title: string; createdAt: string } // createdAt: ISO-8601 UTC from the API
export type SearchState = { query: string; hits: Hit[]; loading: boolean; error?: string }
export type Listener = (state: SearchState) => void

export interface SearchApi {
  // GET /accounts/:accountId/search?q=...
  search(accountId: string, query: string): Promise<Hit[]>
}

export interface Win {
  addEventListener(type: "online" | "focus", fn: () => void): void
  removeEventListener(type: "online" | "focus", fn: () => void): void
}

const cache = new Map<string, Hit[]>()

export class SearchStore {
  #state: SearchState = { query: "", hits: [], loading: false }
  #listeners: Listener[] = []
  #api: SearchApi
  #accountId: string

  constructor(api: SearchApi, accountId: string) {
    this.#api = api
    this.#accountId = accountId
  }

  get state(): SearchState {
    return this.#state
  }

  switchAccount(accountId: string): void {
    this.#accountId = accountId
  }

  // Each widget on the page calls this when it mounts; returns an unsubscribe function.
  subscribe(listener: Listener, win: Win): () => void {
    this.#listeners.push(listener)
    win.addEventListener("online", () => this.search(this.#state.query))
    win.addEventListener("focus", () => this.search(this.#state.query))
    return () => {
      this.#listeners = this.#listeners.filter((l) => l !== listener)
    }
  }

  // Called on every keystroke.
  async search(query: string): Promise<void> {
    this.#state.query = query
    this.#state.loading = true
    this.#emit()

    const cached = cache.get(query)
    if (cached) {
      this.#state.hits = cached
      this.#state.loading = false
      this.#emit()
      return
    }

    try {
      const hits = await this.#fetchWithRetry(query)
      cache.set(query, hits)
      this.#state.hits = hits
      this.#state.error = undefined
    } catch (e) {
      this.#state.error = String(e)
    }
    this.#state.loading = false
    this.#emit()
  }

  async #fetchWithRetry(query: string): Promise<Hit[]> {
    let lastError: unknown
    for (let attempt = 0; attempt < 5; attempt++) {
      try {
        return await this.#api.search(this.#accountId, query)
      } catch (e) {
        lastError = e
      }
    }
    throw lastError
  }

  #emit(): void {
    for (const l of this.#listeners) l(this.#state)
  }
}

// Groups hits under "Today", "Yesterday" or the date, for the dropdown's section headers.
export function groupByDay(hits: Hit[], now: Date = new Date()): Map<string, Hit[]> {
  const today = now.toISOString().slice(0, 10)
  const yesterday = new Date(now.getTime() - 86_400_000).toISOString().slice(0, 10)
  const groups = new Map<string, Hit[]>()
  for (const hit of hits) {
    const day = hit.createdAt.slice(0, 10)
    const label = day === today ? "Today" : day === yesterday ? "Yesterday" : day
    groups.set(label, [...(groups.get(label) ?? []), hit])
  }
  return groups
}
