// Leveled problem: a feature-flag service with targeting, percentage rollouts and audited rollback.

/** Deterministic 0-99 bucket for a user on a flag (32-bit FNV-1a of "flag:userId", mod 100). Given. */
export function bucket(flag: string, userId: string): number {
  const s = `${flag}:${userId}`
  let h = 0x811c9dc5
  for (let i = 0; i < s.length; i++) {
    h ^= s.charCodeAt(i)
    h = Math.imul(h, 0x01000193) >>> 0
  }
  return h % 100
}

type Rule = { attribute: string; values: readonly string[]; result: boolean }
type Config = {
  readonly enabled: boolean
  readonly rules: readonly Rule[]
  readonly overrides: ReadonlyMap<string, boolean>
  readonly rollout: number
}
/** Every change appends a version holding the whole config after it (null = deleted). Never mutated. */
type Version = { timestamp: number; action: string; config: Config | null }

export class FlagService {
  private versions = new Map<string, Version[]>()

  private current(name: string): Config | null {
    return this.versions.get(name)?.at(-1)?.config ?? null
  }

  private record(timestamp: number, name: string, action: string, config: Config | null): true {
    const list = this.versions.get(name) ?? []
    list.push({ timestamp, action, config })
    this.versions.set(name, list)
    return true
  }

  /** Apply `change` to the live config and record it; false if the flag doesn't exist. */
  private update(timestamp: number, name: string, action: string, change: (c: Config) => Config): boolean {
    const config = this.current(name)
    return config !== null && this.record(timestamp, name, action, change(config))
  }

  // ---- level 1 ----

  createFlag(timestamp: number, name: string, enabled: boolean): boolean {
    if (this.current(name)) return false
    return this.record(timestamp, name, "create", { enabled, rules: [], overrides: new Map(), rollout: 100 })
  }

  setEnabled(timestamp: number, name: string, enabled: boolean): boolean {
    return this.update(timestamp, name, enabled ? "enable" : "disable", (c) => ({ ...c, enabled }))
  }

  deleteFlag(timestamp: number, name: string): boolean {
    return this.current(name) !== null && this.record(timestamp, name, "delete", null)
  }

  isEnabled(timestamp: number, name: string, userId: string, attributes: Readonly<Record<string, string>>): boolean {
    const c = this.current(name)
    if (!c?.enabled) return false
    const override = c.overrides.get(userId)
    if (override !== undefined) return override
    for (const rule of c.rules) {
      const value = attributes[rule.attribute]
      if (value !== undefined && rule.values.includes(value)) return rule.result
    }
    return bucket(name, userId) < c.rollout
  }

  // ---- level 2 ----

  addRule(timestamp: number, name: string, attribute: string, values: string[], result: boolean): boolean {
    const rule: Rule = { attribute, values: [...values], result }
    return this.update(timestamp, name, "add-rule", (c) => ({ ...c, rules: [...c.rules, rule] }))
  }

  clearRules(timestamp: number, name: string): boolean {
    return this.update(timestamp, name, "clear-rules", (c) => ({ ...c, rules: [] }))
  }

  setOverride(timestamp: number, name: string, userId: string, value: boolean): boolean {
    return this.update(timestamp, name, "override", (c) => ({ ...c, overrides: new Map(c.overrides).set(userId, value) }))
  }

  // ---- level 3 ----

  setRollout(timestamp: number, name: string, percent: number): boolean {
    if (!Number.isInteger(percent) || percent < 0 || percent > 100) return false
    return this.update(timestamp, name, "rollout", (c) => ({ ...c, rollout: percent }))
  }

  // ---- level 4 ----

  history(name: string): string[] {
    return (this.versions.get(name) ?? []).map((v) => `${v.timestamp}:${v.action}`)
  }

  rollback(timestamp: number, name: string, toTimestamp: number): boolean {
    const target = (this.versions.get(name) ?? []).findLast((v) => v.timestamp <= toTimestamp)
    return target !== undefined && this.record(timestamp, name, "rollback", target.config)
  }
}
