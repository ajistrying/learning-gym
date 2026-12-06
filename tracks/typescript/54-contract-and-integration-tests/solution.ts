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
    let repo: NoteRepo
    beforeEach(async () => {
      fx = await makeRepo()
      repo = fx.repo
    })
    afterEach(async () => {
      await fx.cleanup?.()
    })

    test("create returns the stored note with an id", async () => {
      const note = await repo.create({ title: "groceries", body: "milk" })
      assert.deepEqual(note, { id: note.id, title: "groceries", body: "milk" })
      assert.deepEqual(await repo.get(note.id), note)
    })

    test("get and update return undefined, remove false, for an unknown id", async () => {
      assert.equal(await repo.get("nope"), undefined)
      assert.equal(await repo.update("nope", { title: "x" }), undefined)
      assert.equal(await repo.remove("nope"), false)
    })

    test("list keeps creation order, past ten notes too", async () => {
      const titles = Array.from({ length: 12 }, (_, i) => `note ${i}`)
      for (const title of titles) await repo.create({ title, body: "" })
      assert.deepEqual((await repo.list()).map((n) => n.title), titles)
    })

    test("ids stay unique after a removal", async () => {
      const a = await repo.create({ title: "a", body: "" })
      const b = await repo.create({ title: "b", body: "" })
      await repo.remove(a.id)
      const c = await repo.create({ title: "c", body: "" })
      assert.notEqual(c.id, b.id)
      assert.deepEqual((await repo.list()).map((n) => n.title), ["b", "c"])
    })

    test("update merges the patch and the change sticks", async () => {
      const note = await repo.create({ title: "draft", body: "keep me" })
      const updated = await repo.update(note.id, { title: "final" })
      assert.deepEqual(updated, { id: note.id, title: "final", body: "keep me" })
      assert.deepEqual(await repo.get(note.id), updated)
    })

    test("remove deletes once", async () => {
      const note = await repo.create({ title: "temp", body: "" })
      assert.equal(await repo.remove(note.id), true)
      assert.equal(await repo.get(note.id), undefined)
      assert.equal(await repo.remove(note.id), false)
    })

    test("notes handed out are copies", async () => {
      const note = await repo.create({ title: "original", body: "" })
      note.title = "changed via create's result"
      const got = await repo.get(note.id)
      assert.ok(got)
      got.title = "changed via get's result"
      ;(await repo.list())[0]!.title = "changed via list's result"
      assert.equal((await repo.get(note.id))?.title, "original")
    })
  })
}

async function fileRepo(): Promise<Required<Fixture> & { path: string }> {
  const dir = await mkdtemp(join(tmpdir(), "notes-"))
  const path = join(dir, "notes.json")
  return { repo: new JsonFileNoteRepo(path), path, cleanup: () => rm(dir, { recursive: true, force: true }) }
}

repoContract("InMemoryNoteRepo", async () => ({ repo: new InMemoryNoteRepo() }))
repoContract("JsonFileNoteRepo", fileRepo)

describe("JsonFileNoteRepo on disk", () => {
  test("a new instance on the same file sees earlier writes and never reuses an id", async () => {
    const { repo, path, cleanup } = await fileRepo()
    try {
      const a = await repo.create({ title: "a", body: "" })
      await repo.remove(a.id)
      const b = await repo.create({ title: "b", body: "" })
      const reopened = new JsonFileNoteRepo(path)
      assert.deepEqual(await reopened.list(), [b])
      const c = await reopened.create({ title: "c", body: "" })
      assert.ok(![a.id, b.id].includes(c.id))
    } finally {
      await cleanup()
    }
  })
})

describe("handler (with an in-memory repo as the fake)", () => {
  let handle: ReturnType<typeof makeHandler>
  beforeEach(() => {
    handle = makeHandler(new InMemoryNoteRepo())
  })
  const post = (body: unknown) => handle({ method: "POST", path: "/notes", body })

  test("POST creates a note: 201 and the note, then GET finds it", async () => {
    const res = await post({ title: "hi", body: "there" })
    assert.equal(res.status, 201)
    const note = res.body as { id: string }
    assert.deepEqual(await handle({ method: "GET", path: `/notes/${note.id}` }), { status: 200, body: res.body })
    assert.deepEqual(await handle({ method: "GET", path: "/notes" }), { status: 200, body: [res.body] })
  })

  test("POST rejects a missing, empty or blank title, or a missing body", async () => {
    for (const body of [undefined, {}, { title: "", body: "" }, { title: "   ", body: "x" }, { title: "ok" }]) {
      assert.equal((await post(body)).status, 400, JSON.stringify(body))
    }
    assert.deepEqual(await handle({ method: "GET", path: "/notes" }), { status: 200, body: [] })
  })

  test("GET an unknown id is 404", async () => {
    assert.equal((await handle({ method: "GET", path: "/notes/42" })).status, 404)
  })

  test("DELETE is 204 the first time, 404 after", async () => {
    const { body } = await post({ title: "bye", body: "" })
    const path = `/notes/${(body as { id: string }).id}`
    assert.deepEqual(await handle({ method: "DELETE", path }), { status: 204 })
    assert.equal((await handle({ method: "DELETE", path })).status, 404)
    assert.equal((await handle({ method: "GET", path })).status, 404)
  })

  test("wrong method is 405, unknown path 404", async () => {
    assert.equal((await handle({ method: "PUT", path: "/notes" })).status, 405)
    assert.equal((await handle({ method: "GET", path: "/users" })).status, 404)
  })
})
