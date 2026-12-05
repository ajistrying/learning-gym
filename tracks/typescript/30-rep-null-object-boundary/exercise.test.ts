import { test } from "node:test"
import assert from "node:assert/strict"
import { GUEST, avatarUrl, displayName, locationLine, parseProfile, profileCard } from "./exercise.ts"
import type { Profile } from "./exercise.ts"

const card = (raw: unknown) => profileCard(parseProfile(raw))

test("pinned: a complete user", () => {
  const raw = { name: "Ana", email: "ana@example.com", avatar: { url: "/u/ana.png" }, address: { city: "Lisbon", country: "PT" } }
  assert.equal(card(raw), "Ana (Lisbon, PT) /u/ana.png")
})

test("pinned: missing and null pieces fall back", () => {
  assert.equal(card({ name: "Bo", avatar: null, address: { city: null, country: "BR" } }), "Bo (BR) /img/default-avatar.png")
  assert.equal(card({ name: "Cy", avatar: {}, address: { city: "Paris" } }), "Cy /img/default-avatar.png")
  assert.equal(card({ name: "" }), "Guest /img/default-avatar.png")
})

test("null object: logged-out or garbage input becomes GUEST", () => {
  for (const raw of [null, undefined, "oops", 42]) assert.deepEqual(parseProfile(raw), GUEST)
  assert.deepEqual(GUEST, { name: "Guest", avatarUrl: "/img/default-avatar.png", city: "", country: "" })
  assert.equal(card(null), "Guest /img/default-avatar.png")
})

test("mistyped fields are treated as missing", () => {
  assert.equal(card({ name: 5, avatar: { url: false }, address: "Lisbon" }), "Guest /img/default-avatar.png")
})

test("new: with no name, show the email's local part, not the whole address", () => {
  assert.equal(displayName(parseProfile({ email: "dee@example.com" })), "dee")
  assert.equal(displayName(parseProfile({ name: null, email: "eve@corp.io" })), "eve")
})

test("structure: the view functions trust their Profile (no null checks)", () => {
  for (const fn of [displayName, avatarUrl, locationLine, profileCard]) {
    assert.doesNotMatch(fn.toString(), /\bnull\b|\bundefined\b|\?\.|\?\?|&&/, fn.name)
  }
})

// Type-level tests: checked by tsc, never run. Each marked line must NOT compile.
export function typeTests() {
  // @ts-expect-error views take a parsed Profile, never raw API data or null
  displayName(null)
  // @ts-expect-error every Profile field is required: there is nothing left to check for
  const partial: Profile = { name: "Ana" }
  void partial
}
