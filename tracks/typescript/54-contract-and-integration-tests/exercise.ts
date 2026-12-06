/**
 * Write tests for the notes service in impl.ts:
 *   1. ONE contract suite (a function that registers tests for any NoteRepo factory), run against
 *      both InMemoryNoteRepo and JsonFileNoteRepo (the file one writes to a fresh temp dir per test).
 *   2. Anything only the file store promises (a new instance on the same file).
 *   3. Handler tests that use an in-memory repo as the fake.
 *
 * Run `gym check`: your tests must pass on impl.ts AND fail on each planted buggy variant.
 */
import { afterEach, beforeEach, describe, test } from "node:test"
import assert from "node:assert/strict"
import { mkdtemp, rm } from "node:fs/promises"
import { tmpdir } from "node:os"
import { join } from "node:path"
import { InMemoryNoteRepo, JsonFileNoteRepo, makeHandler, type NoteRepo } from "./impl.ts"

type Fixture = { repo: NoteRepo; cleanup?: () => Promise<void> }

function repoContract(name: string, makeRepo: () => Promise<Fixture>): void {
  describe(`${name} honours the NoteRepo contract`, () => {
    let fx: Fixture
    beforeEach(async () => {
      fx = await makeRepo()
    })
    afterEach(async () => {
      await fx.cleanup?.()
    })

    test("create returns the note with an id", async () => {
      const note = await fx.repo.create({ title: "groceries", body: "milk" })
      assert.deepEqual(await fx.repo.get(note.id), note)
    })

    // TODO: the rest of the contract (see the NoteRepo doc comment in impl.ts).
  })
}

repoContract("InMemoryNoteRepo", async () => ({ repo: new InMemoryNoteRepo() }))
// TODO: run the same contract against JsonFileNoteRepo, in a temp dir that cleanup removes.

describe("handler", () => {
  test("GET /notes starts empty", async () => {
    const handle = makeHandler(new InMemoryNoteRepo())
    assert.deepEqual(await handle({ method: "GET", path: "/notes" }), { status: 200, body: [] })
  })

  // TODO: POST validation, GET by id, DELETE.
})

// (These are imported for the tests you'll add.)
void [mkdtemp, rm, tmpdir, join, JsonFileNoteRepo]
