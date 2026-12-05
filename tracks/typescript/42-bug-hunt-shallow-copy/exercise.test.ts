import { test } from "node:test"
import assert from "node:assert/strict"
import { DEFAULT_SETTINGS, SettingsStore } from "./exercise.ts"

test("theme changes can be undone (already works)", () => {
  const store = new SettingsStore()
  store.setTheme("dark")
  assert.equal(store.current.theme, "dark")
  assert.equal(store.undo(), true)
  assert.equal(store.current.theme, "light")
  assert.equal(store.undo(), false)
})

test("unmuting can be undone (already works)", () => {
  const store = new SettingsStore({ ...DEFAULT_SETTINGS, mutedChannels: ["random"] })
  store.unmuteChannel("random")
  assert.deepEqual(store.current.mutedChannels, [])
  store.undo()
  assert.deepEqual(store.current.mutedChannels, ["random"])
})

test("undo restores notification settings", () => {
  const store = new SettingsStore()
  store.setNotification("email", false)
  store.setNotification("digestHour", 18)
  assert.deepEqual(store.current.notifications, { email: false, push: true, digestHour: 18 })
  store.undo()
  assert.deepEqual(store.current.notifications, { email: false, push: true, digestHour: 9 })
  store.undo()
  assert.deepEqual(store.current.notifications, { email: true, push: true, digestHour: 9 })
})

test("undo restores muted channels", () => {
  const store = new SettingsStore()
  store.muteChannel("random")
  store.muteChannel("memes")
  store.undo()
  assert.deepEqual(store.current.mutedChannels, ["random"])
})

test("one user's changes never leak into the defaults or another user's settings", () => {
  const alice = new SettingsStore()
  alice.muteChannel("random")
  alice.setNotification("push", false)
  const bob = new SettingsStore()
  assert.deepEqual(bob.current.mutedChannels, [])
  assert.equal(bob.current.notifications.push, true)
  assert.deepEqual(DEFAULT_SETTINGS.mutedChannels, [])
  assert.equal(DEFAULT_SETTINGS.notifications.push, true)
})
