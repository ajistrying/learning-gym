import { test } from "node:test"
import assert from "node:assert/strict"
import { leaderboard, medianScore, namesAlphabetical, topScores, type Player } from "./exercise.ts"

const roster = (): Player[] => [
  { name: "zoe", score: 9 },
  { name: "amir", score: 100 },
  { name: "Bea", score: 25 },
  { name: "cy", score: 25 },
  { name: "dan", score: 7 },
]

test("namesAlphabetical ignores case (already works)", () => {
  assert.deepEqual(namesAlphabetical(roster()), ["amir", "Bea", "cy", "dan", "zoe"])
})

test("medianScore of nobody is undefined (already works)", () => {
  assert.equal(medianScore([]), undefined)
})

test("leaderboard ranks by score, ties share a rank and go by name", () => {
  assert.deepEqual(leaderboard(roster()), [
    { rank: 1, name: "amir", score: 100 },
    { rank: 2, name: "Bea", score: 25 },
    { rank: 2, name: "cy", score: 25 },
    { rank: 4, name: "zoe", score: 9 },
    { rank: 5, name: "dan", score: 7 },
  ])
})

test("leaderboard leaves the roster in sign-up order", () => {
  const players = roster()
  leaderboard(players)
  assert.deepEqual(players.map((p) => p.name), ["zoe", "amir", "Bea", "cy", "dan"])
})

test("topScores returns the highest scores, highest first", () => {
  assert.deepEqual(topScores(roster(), 3), [100, 25, 25])
})

test("medianScore uses numeric order", () => {
  assert.equal(medianScore(roster()), 25)
  assert.equal(medianScore([{ name: "a", score: 10 }, { name: "b", score: 9 }, { name: "c", score: 80 }, { name: "d", score: 200 }]), 45)
})
