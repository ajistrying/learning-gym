// User settings with undo: every change records the previous state so the UI can step back.

export type Settings = {
  theme: "light" | "dark"
  notifications: { email: boolean; push: boolean; digestHour: number }
  mutedChannels: string[]
}

export const DEFAULT_SETTINGS: Settings = {
  theme: "light",
  notifications: { email: true, push: true, digestHour: 9 },
  mutedChannels: [],
}

type NotificationSettings = Settings["notifications"]

export class SettingsStore {
  #current: Settings
  readonly #history: Settings[] = []

  constructor(initial: Settings = DEFAULT_SETTINGS) {
    this.#current = { ...initial }
  }

  get current(): Settings {
    return this.#current
  }

  get canUndo(): boolean {
    return this.#history.length > 0
  }

  setTheme(theme: Settings["theme"]): void {
    this.#commit({ ...this.#current, theme })
  }

  setNotification<K extends keyof NotificationSettings>(key: K, value: NotificationSettings[K]): void {
    const notifications = { ...this.#current.notifications }
    notifications[key] = value
    this.#commit({ ...this.#current, notifications })
  }

  muteChannel(channel: string): void {
    if (this.#current.mutedChannels.includes(channel)) return
    this.#commit({ ...this.#current, mutedChannels: [...this.#current.mutedChannels, channel] })
  }

  unmuteChannel(channel: string): void {
    if (!this.#current.mutedChannels.includes(channel)) return
    this.#commit({ ...this.#current, mutedChannels: this.#current.mutedChannels.filter((c) => c !== channel) })
  }

  /** Step back one change; returns false when there is nothing to undo. */
  undo(): boolean {
    const previous = this.#history.pop()
    if (!previous) return false
    this.#current = previous
    return true
  }

  #commit(next: Settings): void {
    this.#history.push(this.#current)
    this.#current = next
  }
}
