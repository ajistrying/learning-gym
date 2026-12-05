// Leveled problem: a chat service with channels, threads, mentions, edits and unread counts.
// Implement one level at a time (see lesson.md).

export class ChatService {
  // ---- level 1 ----

  /** Create a channel. False if it exists. */
  createChannel(timestamp: number, channelId: string): boolean {
    throw new Error("not implemented")
  }

  /** Add a member. False if the channel is unknown or the user is already a member. */
  join(timestamp: number, userId: string, channelId: string): boolean {
    throw new Error("not implemented")
  }

  /** Post a top-level message; returns "m1", "m2", ... or null (not a member, unknown channel, blank text). */
  post(timestamp: number, userId: string, channelId: string, text: string): string | null {
    throw new Error("not implemented")
  }

  /** Top-level messages in posting order, rendered "m1 ann: hello". [] for unknown channels. */
  channelMessages(channelId: string): string[] {
    throw new Error("not implemented")
  }

  // ---- level 2 ----

  /** Reply in the thread of `messageId` (replying to a reply joins its root's thread). Same id sequence as post. */
  reply(timestamp: number, userId: string, messageId: string, text: string): string | null {
    throw new Error("not implemented")
  }

  /** The root then its replies in order, rendered like channelMessages. Any message id of the thread works. */
  thread(messageId: string): string[] {
    throw new Error("not implemented")
  }

  /** Ids of messages that @-mention `userId`, in posting order. */
  mentions(userId: string): string[] {
    throw new Error("not implemented")
  }

  // ---- level 3 ----

  /** Replace the text of your own, not-deleted message. */
  edit(timestamp: number, userId: string, messageId: string, text: string): boolean {
    throw new Error("not implemented")
  }

  /** Delete your own message (soft: it renders as "m1 [deleted]"). */
  delete(timestamp: number, userId: string, messageId: string): boolean {
    throw new Error("not implemented")
  }

  /** Every text the message has had, oldest first. [] if unknown. */
  history(messageId: string): string[] {
    throw new Error("not implemented")
  }

  // ---- level 4 ----

  /** Mark everything in the channel posted at or before `timestamp` as read for the user. False if not a member. */
  markRead(timestamp: number, userId: string, channelId: string): boolean {
    throw new Error("not implemented")
  }

  /** Unread messages (posts and replies) by others in the channel; null if not a member. */
  unreadCount(userId: string, channelId: string): number | null {
    throw new Error("not implemented")
  }

  /** Unread messages that mention the user, across all their channels. */
  unreadMentions(userId: string): number {
    throw new Error("not implemented")
  }
}
