# Leveled problem: chat service

A Slack-shaped backend in four levels. Implement `ChatService` in `exercise.ts`; each level adds
requirements to the same class, and the earlier levels' tests must keep passing.

Mutating methods take `timestamp` first; timestamps never decrease (equal is allowed). Refused
calls return `false`/`null` and change nothing.

## Level 1: channels and posting (~15 min)

- `createChannel(timestamp, channelId)`: `false` if it exists.
- `join(timestamp, userId, channelId)`: `false` for an unknown channel or an existing member.
- `post(timestamp, userId, channelId, text)`: returns a message id `"m1"`, `"m2"`, ... from one
  counter shared by all channels. `null` if the user isn't a member (or the channel is unknown) or
  the text is blank (`text.trim() === ""`).
- `channelMessages(channelId)`: the channel's top-level messages in posting order, rendered as
  `"m1 ann: hello"`. `[]` for unknown channels.

## Level 2: threads and mentions (~20 min)

- `reply(timestamp, userId, messageId, text)`: posts a reply in the thread of `messageId`; the id
  comes from the same counter as `post`. Threads are **one level deep**: replying to a reply adds
  to the root's thread. `null` if the parent is unknown, the user isn't a member of its channel, or
  the text is blank. Replies never appear in `channelMessages`.
- `thread(messageId)`: the root followed by its replies in posting order, rendered like
  `channelMessages`. Passing any message of the thread (root or reply) gives the same result. `[]`
  for an unknown id.
- `mentions(userId)`: ids (posting order) of messages, posts and replies, whose text contains
  `@userId` as a whole word: match `/@(\w+)/g` and compare the captured name exactly, so `@bobby`
  doesn't mention `bob` and `bob@example.com` doesn't either, but `@bob!` does. Only messages in
  channels the user is currently a member of count, and **your own messages never mention you**.

## Level 3: edit and delete (~20 min)

- `edit(timestamp, userId, messageId, text)`: only the author, only if not deleted, text not blank.
  Rendering gains a suffix: `"m1 ann: hello (edited)"` once a message has been edited at least once.
- `delete(timestamp, userId, messageId)`: only the author, only once. Deletion is **soft**: the
  message keeps its place and renders as `"m1 [deleted]"` in channel lists and threads (so a thread
  under a deleted root still makes sense). A deleted message can't be edited or replied to.
- `history(messageId)`: every text the message has had, oldest first, kept even after deletion.
  `[]` for an unknown id.
- Mentions follow the **current** text: an edit can add or remove a mention, and deleted messages
  never mention anyone.

## Level 4: unread counts (~20 min)

- Each member has a read position per channel. Joining sets it to the join timestamp, so history
  from before you joined is never unread.
- `markRead(timestamp, userId, channelId)`: everything posted at or before `timestamp` is read.
  `false` if not a member.
- A message is **unread** for a user when it's in their channel, posted strictly after their read
  position, not deleted, and not written by them. Posts and replies both count.
- `unreadCount(userId, channelId)`: number of unread messages; `null` if not a member.
- `unreadMentions(userId)`: unread messages that mention the user (level 2 rules, current text),
  summed over all their channels.

## Design for later levels

- Store **every** message, post or reply, in one `Map<id, Message>` with a `root: string | null`
  field. Channel lists, threads, mentions and unread counts are then all filters over the same
  ordered collection; no second store to keep in sync.
- Keep a message's texts as an array `versions` from level 1 (`["hello"]`). Edit is a push, history
  is a copy, "current text" is `versions.at(-1)`, and "(edited)" is `versions.length > 1`.
- Put rendering in one private `render(message)` and the mention test in one private
  `mentionsUser(message, userId)`. Level 3 changes both, and level 4 reuses the second.
- Membership plus read position fit in one structure: `Map<channelId, Map<userId, lastRead>>`.

## How this connects

- **TS 02 (discriminated unions)**: a message is visible, edited or deleted; here derived from data
  (`versions.length`, `deleted`), but a real API would likely return a union so clients can't render
  a deleted message's text.
- **TS 07 (Result)** and **TS 06 (parse, don't validate)**: blank text and permission checks are
  boundary validation; a production `post` returns *why* it failed.
- **TS 18 (repository)**: the message Map is the repository; unread counts are queries over it.
  At scale you'd keep per-user counters instead of rescanning, a classic follow-up question.
- **Python leveled problems**: compare with the task manager problem, which also grows from CRUD to
  history and per-user views.
