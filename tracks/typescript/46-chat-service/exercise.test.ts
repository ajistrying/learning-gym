import { describe, test } from "node:test"
import assert from "node:assert/strict"
import { ChatService } from "./exercise.ts"

/** A service with channel "dev" (ann, bob, cat) and channel "ops" (ann, dan), all joined at t=0. */
function chat(): ChatService {
  const c = new ChatService()
  c.createChannel(0, "dev")
  c.createChannel(0, "ops")
  for (const u of ["ann", "bob", "cat"]) c.join(0, u, "dev")
  for (const u of ["ann", "dan"]) c.join(0, u, "ops")
  return c
}

describe("level 1", () => {
  test("channels can only be created once", () => {
    const c = new ChatService()
    assert.equal(c.createChannel(1, "dev"), true)
    assert.equal(c.createChannel(2, "dev"), false)
  })

  test("joining needs a real channel and happens once", () => {
    const c = new ChatService()
    c.createChannel(1, "dev")
    assert.equal(c.join(2, "ann", "dev"), true)
    assert.equal(c.join(3, "ann", "dev"), false)
    assert.equal(c.join(3, "ann", "nope"), false)
  })

  test("members post messages with sequential ids, shown in order", () => {
    const c = chat()
    assert.equal(c.post(1, "ann", "dev", "hello"), "m1")
    assert.equal(c.post(2, "dan", "ops", "deploying"), "m2")
    assert.equal(c.post(3, "bob", "dev", "hi ann"), "m3")
    assert.deepEqual(c.channelMessages("dev"), ["m1 ann: hello", "m3 bob: hi ann"])
    assert.deepEqual(c.channelMessages("ops"), ["m2 dan: deploying"])
  })

  test("non-members, unknown channels and blank text can't post", () => {
    const c = chat()
    assert.equal(c.post(1, "dan", "dev", "let me in"), null)
    assert.equal(c.post(1, "ann", "nope", "hello"), null)
    assert.equal(c.post(1, "ann", "dev", "   "), null)
    assert.equal(c.post(2, "ann", "dev", "ok"), "m1")
  })

  test("unknown or empty channels have no messages", () => {
    const c = chat()
    assert.deepEqual(c.channelMessages("dev"), [])
    assert.deepEqual(c.channelMessages("nope"), [])
  })
})

describe("level 2", () => {
  test("replies form a thread and stay out of the channel list", () => {
    const c = chat()
    c.post(1, "ann", "dev", "release today?") // m1
    assert.equal(c.reply(2, "bob", "m1", "yes"), "m2")
    c.post(3, "cat", "dev", "lunch") // m3
    assert.equal(c.reply(4, "ann", "m1", "great"), "m4")
    assert.deepEqual(c.channelMessages("dev"), ["m1 ann: release today?", "m3 cat: lunch"])
    assert.deepEqual(c.thread("m1"), ["m1 ann: release today?", "m2 bob: yes", "m4 ann: great"])
  })

  test("replying to a reply joins the root's thread", () => {
    const c = chat()
    c.post(1, "ann", "dev", "q") // m1
    c.reply(2, "bob", "m1", "a") // m2
    assert.equal(c.reply(3, "cat", "m2", "b"), "m3")
    assert.deepEqual(c.thread("m2"), ["m1 ann: q", "m2 bob: a", "m3 cat: b"])
  })

  test("a message with no replies is a thread of one; unknown ids give []", () => {
    const c = chat()
    c.post(1, "ann", "dev", "solo")
    assert.deepEqual(c.thread("m1"), ["m1 ann: solo"])
    assert.deepEqual(c.thread("m9"), [])
  })

  test("only channel members can reply, to messages that exist", () => {
    const c = chat()
    c.post(1, "ann", "dev", "q")
    assert.equal(c.reply(2, "dan", "m1", "me too"), null)
    assert.equal(c.reply(2, "bob", "m9", "?"), null)
    assert.equal(c.reply(2, "bob", "m1", " "), null)
  })

  test("mentions finds @user in posts and replies, in order", () => {
    const c = chat()
    c.post(1, "ann", "dev", "@bob can you review?") // m1
    c.post(2, "cat", "dev", "cc @bob, @ann") // m2
    c.reply(3, "ann", "m1", "ping @bob") // m3
    c.post(4, "dan", "ops", "@bob is not here") // m4: bob isn't in ops
    assert.deepEqual(c.mentions("bob"), ["m1", "m2", "m3"])
    assert.deepEqual(c.mentions("ann"), ["m2"])
  })

  test("mentions match whole names and skip your own messages", () => {
    const c = chat()
    c.post(1, "cat", "dev", "@bobby and bob@example.com") // m1
    c.post(2, "bob", "dev", "note to self @bob") // m2
    c.post(3, "cat", "dev", "@bob!") // m3
    assert.deepEqual(c.mentions("bob"), ["m3"])
    assert.deepEqual(c.mentions("nobody"), [])
  })
})

describe("level 3", () => {
  test("authors can edit; edited messages are marked", () => {
    const c = chat()
    c.post(1, "ann", "dev", "helo")
    assert.equal(c.edit(2, "ann", "m1", "hello"), true)
    assert.deepEqual(c.channelMessages("dev"), ["m1 ann: hello (edited)"])
  })

  test("history keeps every version, oldest first", () => {
    const c = chat()
    c.post(1, "ann", "dev", "v1")
    c.edit(2, "ann", "m1", "v2")
    c.edit(3, "ann", "m1", "v3")
    assert.deepEqual(c.history("m1"), ["v1", "v2", "v3"])
    assert.deepEqual(c.history("m9"), [])
  })

  test("only the author edits or deletes, and blank edits are refused", () => {
    const c = chat()
    c.post(1, "ann", "dev", "mine")
    assert.equal(c.edit(2, "bob", "m1", "hacked"), false)
    assert.equal(c.delete(2, "bob", "m1"), false)
    assert.equal(c.edit(2, "ann", "m1", ""), false)
    assert.equal(c.edit(2, "ann", "m9", "x"), false)
    assert.deepEqual(c.channelMessages("dev"), ["m1 ann: mine"])
  })

  test("deleted messages keep their place but hide their text", () => {
    const c = chat()
    c.post(1, "ann", "dev", "q") // m1
    c.reply(2, "bob", "m1", "oops") // m2
    c.post(3, "cat", "dev", "later") // m3
    assert.equal(c.delete(4, "bob", "m2"), true)
    assert.equal(c.delete(5, "ann", "m1"), true)
    assert.deepEqual(c.channelMessages("dev"), ["m1 [deleted]", "m3 cat: later"])
    assert.deepEqual(c.thread("m1"), ["m1 [deleted]", "m2 [deleted]"])
  })

  test("deleted messages can't be edited, deleted again or replied to; history remains", () => {
    const c = chat()
    c.post(1, "ann", "dev", "first")
    c.edit(2, "ann", "m1", "second")
    c.delete(3, "ann", "m1")
    assert.equal(c.edit(4, "ann", "m1", "third"), false)
    assert.equal(c.delete(4, "ann", "m1"), false)
    assert.equal(c.reply(4, "bob", "m1", "?"), null)
    assert.deepEqual(c.history("m1"), ["first", "second"])
  })

  test("mentions follow the current text and ignore deleted messages", () => {
    const c = chat()
    c.post(1, "ann", "dev", "@bob look") // m1
    c.post(2, "ann", "dev", "hey all") // m2
    c.post(3, "ann", "dev", "@bob again") // m3
    c.edit(4, "ann", "m1", "never mind")
    c.edit(4, "ann", "m2", "hey @bob")
    c.delete(5, "ann", "m3")
    assert.deepEqual(c.mentions("bob"), ["m2"])
  })
})

describe("level 4", () => {
  test("messages by others since joining are unread", () => {
    const c = chat()
    c.post(1, "ann", "dev", "a")
    c.post(2, "bob", "dev", "b")
    c.reply(3, "cat", "m1", "c")
    assert.equal(c.unreadCount("ann", "dev"), 2)
    assert.equal(c.unreadCount("bob", "dev"), 2)
    assert.equal(c.unreadCount("dan", "ops"), 0)
  })

  test("non-members have no unread count", () => {
    const c = chat()
    assert.equal(c.unreadCount("dan", "dev"), null)
    assert.equal(c.unreadCount("ann", "nope"), null)
  })

  test("history before joining is not unread", () => {
    const c = chat()
    c.post(1, "ann", "dev", "old")
    c.join(5, "dan", "dev")
    c.post(6, "ann", "dev", "new")
    assert.equal(c.unreadCount("dan", "dev"), 1)
  })

  test("markRead covers everything up to and including its timestamp", () => {
    const c = chat()
    c.post(1, "bob", "dev", "a")
    c.post(2, "bob", "dev", "b")
    c.post(3, "bob", "dev", "c")
    assert.equal(c.markRead(2, "ann", "dev"), true)
    assert.equal(c.unreadCount("ann", "dev"), 1)
    assert.equal(c.markRead(3, "dan", "dev"), false)
    assert.equal(c.markRead(3, "ann", "nope"), false)
  })

  test("deleted messages stop counting as unread", () => {
    const c = chat()
    c.post(1, "bob", "dev", "a")
    c.post(2, "bob", "dev", "b")
    c.delete(3, "bob", "m1")
    assert.equal(c.unreadCount("ann", "dev"), 1)
  })

  test("unreadMentions counts unread mentions across channels", () => {
    const c = chat()
    c.post(1, "bob", "dev", "@ann one") // m1
    c.reply(2, "cat", "m1", "@ann two") // m2
    c.post(3, "dan", "ops", "@ann three") // m3
    c.post(4, "dan", "ops", "no mention") // m4
    assert.equal(c.unreadMentions("ann"), 3)
    c.markRead(2, "ann", "dev")
    assert.equal(c.unreadMentions("ann"), 1)
    c.markRead(9, "ann", "ops")
    assert.equal(c.unreadMentions("ann"), 0)
    assert.equal(c.unreadMentions("zed"), 0)
  })

  test("an edit that adds a mention to an unread message counts", () => {
    const c = chat()
    c.post(1, "bob", "dev", "hi")
    assert.equal(c.unreadMentions("ann"), 0)
    c.edit(2, "bob", "m1", "hi @ann")
    assert.equal(c.unreadMentions("ann"), 1)
  })
})
