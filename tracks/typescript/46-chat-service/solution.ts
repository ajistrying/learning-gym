// Leveled problem: a chat service with channels, threads, mentions, edits and unread counts.

type Message = {
  id: string
  channel: string
  author: string
  postedAt: number
  root: string | null // null for a top-level message, else the id of the thread's root
  versions: string[] // every text it has had, oldest first; the last one is current
  deleted: boolean
}

const MENTION = /@(\w+)/g

export class ChatService {
  /** channel id -> (member id -> last-read timestamp) */
  private channels = new Map<string, Map<string, number>>()
  private messages = new Map<string, Message>() // insertion order = posting order
  private nextId = 1

  private isMember(userId: string, channelId: string): boolean {
    return this.channels.get(channelId)?.has(userId) ?? false
  }

  private add(timestamp: number, userId: string, channel: string, root: string | null, text: string): string {
    const id = `m${this.nextId++}`
    this.messages.set(id, { id, channel, author: userId, postedAt: timestamp, root, versions: [text], deleted: false })
    return id
  }

  private render(m: Message): string {
    if (m.deleted) return `${m.id} [deleted]`
    return `${m.id} ${m.author}: ${m.versions.at(-1)}${m.versions.length > 1 ? " (edited)" : ""}`
  }

  private mentionsUser(m: Message, userId: string): boolean {
    if (m.deleted || m.author === userId) return false
    return [...(m.versions.at(-1) ?? "").matchAll(MENTION)].some((match) => match[1] === userId)
  }

  // ---- level 1 ----

  createChannel(timestamp: number, channelId: string): boolean {
    if (this.channels.has(channelId)) return false
    this.channels.set(channelId, new Map())
    return true
  }

  join(timestamp: number, userId: string, channelId: string): boolean {
    const members = this.channels.get(channelId)
    if (!members || members.has(userId)) return false
    members.set(userId, timestamp) // nothing posted before joining is unread
    return true
  }

  post(timestamp: number, userId: string, channelId: string, text: string): string | null {
    if (!this.isMember(userId, channelId) || text.trim() === "") return null
    return this.add(timestamp, userId, channelId, null, text)
  }

  channelMessages(channelId: string): string[] {
    return [...this.messages.values()]
      .filter((m) => m.channel === channelId && m.root === null)
      .map((m) => this.render(m))
  }

  // ---- level 2 ----

  reply(timestamp: number, userId: string, messageId: string, text: string): string | null {
    const parent = this.messages.get(messageId)
    if (!parent || parent.deleted || !this.isMember(userId, parent.channel) || text.trim() === "") return null
    return this.add(timestamp, userId, parent.channel, parent.root ?? parent.id, text)
  }

  thread(messageId: string): string[] {
    const m = this.messages.get(messageId)
    if (!m) return []
    const root = m.root ?? m.id
    return [...this.messages.values()].filter((x) => x.id === root || x.root === root).map((x) => this.render(x))
  }

  mentions(userId: string): string[] {
    return [...this.messages.values()]
      .filter((m) => this.isMember(userId, m.channel) && this.mentionsUser(m, userId))
      .map((m) => m.id)
  }

  // ---- level 3 ----

  edit(timestamp: number, userId: string, messageId: string, text: string): boolean {
    const m = this.messages.get(messageId)
    if (!m || m.deleted || m.author !== userId || text.trim() === "") return false
    m.versions.push(text)
    return true
  }

  delete(timestamp: number, userId: string, messageId: string): boolean {
    const m = this.messages.get(messageId)
    if (!m || m.deleted || m.author !== userId) return false
    m.deleted = true
    return true
  }

  history(messageId: string): string[] {
    return [...(this.messages.get(messageId)?.versions ?? [])]
  }

  // ---- level 4 ----

  markRead(timestamp: number, userId: string, channelId: string): boolean {
    const members = this.channels.get(channelId)
    if (!members?.has(userId)) return false
    members.set(userId, timestamp)
    return true
  }

  private unread(userId: string, channelId: string): Message[] {
    const lastRead = this.channels.get(channelId)?.get(userId) ?? Infinity
    return [...this.messages.values()].filter(
      (m) => m.channel === channelId && !m.deleted && m.author !== userId && m.postedAt > lastRead,
    )
  }

  unreadCount(userId: string, channelId: string): number | null {
    return this.isMember(userId, channelId) ? this.unread(userId, channelId).length : null
  }

  unreadMentions(userId: string): number {
    let count = 0
    for (const [channelId, members] of this.channels) {
      if (members.has(userId)) count += this.unread(userId, channelId).filter((m) => this.mentionsUser(m, userId)).length
    }
    return count
  }
}
