// Leveled problem: a URL shortener with aliases, expiry and click analytics.

type Link = {
  code: string
  owner: string
  url: string
  expiresAt: number | null
  clicks: number
}

const ALIAS = /^[a-z0-9-]{3,30}$/
const byText = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0)

export class LinkShortener {
  // Map keeps insertion order, which is creation order because a reused code is deleted first.
  private links = new Map<string, Link>()
  private nextId = 1
  private userClicks = new Map<string, number>()

  /** The link holding `code` if it exists and has not expired at `timestamp`. Every level reads through this. */
  private live(code: string, timestamp: number): Link | null {
    const link = this.links.get(code)
    return link && (link.expiresAt === null || timestamp < link.expiresAt) ? link : null
  }

  private add(userId: string, url: string, code: string): void {
    this.links.delete(code) // an expired link that held this code is discarded with its stats
    this.links.set(code, { code, owner: userId, url, expiresAt: null, clicks: 0 })
    if (!this.userClicks.has(userId)) this.userClicks.set(userId, 0)
  }

  private liveLinks(timestamp: number): Link[] {
    return [...this.links.values()].filter((link) => this.live(link.code, timestamp))
  }

  // ---- level 1 ----

  create(timestamp: number, userId: string, url: string): string {
    let code: string
    do code = `l${this.nextId++}`
    while (this.live(code, timestamp))
    this.add(userId, url, code)
    return code
  }

  resolve(timestamp: number, code: string): string | null {
    const link = this.live(code, timestamp)
    if (!link) return null
    link.clicks++
    this.userClicks.set(link.owner, (this.userClicks.get(link.owner) ?? 0) + 1)
    return link.url
  }

  delete(timestamp: number, userId: string, code: string): boolean {
    const link = this.live(code, timestamp)
    return link !== null && link.owner === userId && this.links.delete(code)
  }

  // ---- level 2 ----

  createAlias(timestamp: number, userId: string, url: string, alias: string): boolean {
    if (!ALIAS.test(alias) || this.live(alias, timestamp)) return false
    this.add(userId, url, alias)
    return true
  }

  listByUser(timestamp: number, userId: string): string[] {
    return this.liveLinks(timestamp).filter((link) => link.owner === userId).map((link) => link.code)
  }

  // ---- level 3 ----

  setExpiry(timestamp: number, userId: string, code: string, ttl: number): boolean {
    const link = this.live(code, timestamp)
    if (!link || link.owner !== userId || ttl <= 0) return false
    link.expiresAt = timestamp + ttl
    return true
  }

  // ---- level 4 ----

  clicks(timestamp: number, code: string): number | null {
    return this.live(code, timestamp)?.clicks ?? null
  }

  topLinks(timestamp: number, k: number): string[] {
    return this.liveLinks(timestamp)
      .sort((a, b) => b.clicks - a.clicks || byText(a.code, b.code))
      .slice(0, k)
      .map((link) => `${link.code}(${link.clicks})`)
  }

  topUsers(timestamp: number, k: number): string[] {
    return [...this.userClicks]
      .sort(([ua, ca], [ub, cb]) => cb - ca || byText(ua, ub))
      .slice(0, k)
      .map(([user, count]) => `${user}(${count})`)
  }
}
