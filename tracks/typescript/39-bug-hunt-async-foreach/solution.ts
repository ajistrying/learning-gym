// Stock sync: pulls quantities from the warehouse API into a local cache and keeps an audit log.

export interface WarehouseApi {
  fetchStock(sku: string): Promise<number>
}

export interface AuditSink {
  write(lines: string[]): Promise<void>
}

export class StockCache {
  readonly #api: WarehouseApi
  readonly #audit: AuditSink
  readonly #stock = new Map<string, number>()
  #pending: string[] = []

  constructor(api: WarehouseApi, audit: AuditSink) {
    this.#api = api
    this.#audit = audit
  }

  quantity(sku: string): number | undefined {
    return this.#stock.get(sku)
  }

  /** Refresh the given SKUs from the API. Resolves with how many SKUs are now cached. */
  async refresh(skus: string[]): Promise<number> {
    await Promise.all(
      skus.map(async (sku) => {
        const qty = await this.#api.fetchStock(sku)
        this.#stock.set(sku, qty)
        this.#pending.push(`refreshed ${sku}=${qty}`)
      }),
    )
    return this.#stock.size
  }

  /** True when every SKU has at least `min` units at the warehouse right now. */
  async allAvailable(skus: string[], min = 1): Promise<boolean> {
    const checks = skus.map(async (sku) => (await this.#api.fetchStock(sku)) >= min)
    return (await Promise.all(checks)).every(Boolean)
  }

  /** Reserve units locally; throws if not enough are cached. */
  reserve(sku: string, units: number): void {
    const have = this.#stock.get(sku) ?? 0
    if (units > have) throw new Error(`not enough ${sku}: have ${have}, want ${units}`)
    this.#stock.set(sku, have - units)
    this.#pending.push(`reserved ${sku}x${units}`)
  }

  /** Flush the audit log. When this resolves, every pending line has been written. */
  async close(): Promise<void> {
    await this.#flush()
  }

  async #flush(): Promise<void> {
    if (this.#pending.length === 0) return
    const lines = this.#pending
    this.#pending = []
    await this.#audit.write(lines)
  }
}
