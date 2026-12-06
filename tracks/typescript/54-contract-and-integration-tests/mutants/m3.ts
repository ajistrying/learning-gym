/** A tiny notes service. Read-only: you write the tests for it in exercise.ts. */
import { readFile, writeFile } from "node:fs/promises"

export type Note = { id: string; title: string; body: string }
export type NoteInput = { title: string; body: string }

/**
 * The contract every repository must honour:
 * - `create` assigns a new id, unique for the life of the store (also across reopening a file store),
 *   and returns the stored note.
 * - `get` returns the note, or undefined for an unknown id.
 * - `list` returns every note in creation order.
 * - `update` merges the patch into the note and returns it, or undefined for an unknown id.
 * - `remove` deletes the note and returns true, or false for an unknown id.
 * - Notes handed in or out are copies: mutating one never changes what's stored.
 */
export interface NoteRepo {
  create(input: NoteInput): Promise<Note>
  get(id: string): Promise<Note | undefined>
  list(): Promise<Note[]>
  update(id: string, patch: Partial<NoteInput>): Promise<Note | undefined>
  remove(id: string): Promise<boolean>
}

export class InMemoryNoteRepo implements NoteRepo {
  readonly #notes = new Map<string, Note>()
  #nextId = 1

  async create(input: NoteInput): Promise<Note> {
    const note = { id: String(this.#nextId++), title: input.title, body: input.body }
    this.#notes.set(note.id, note)
    return { ...note }
  }

  async get(id: string): Promise<Note | undefined> {
    const note = this.#notes.get(id)
    return note && { ...note }
  }

  async list(): Promise<Note[]> {
    return [...this.#notes.values()].map((n) => ({ ...n }))
  }

  async update(id: string, patch: Partial<NoteInput>): Promise<Note | undefined> {
    const note = this.#notes.get(id)
    if (!note) return undefined
    if (patch.title !== undefined) note.title = patch.title
    if (patch.body !== undefined) note.body = patch.body
    return { ...note }
  }

  async remove(id: string): Promise<boolean> {
    return this.#notes.delete(id)
  }
}

type FileData = { nextId: number; notes: Note[] }

/** Keeps everything in one JSON file. A new instance on the same path sees what earlier ones wrote. */
export class JsonFileNoteRepo implements NoteRepo {
  readonly #path: string

  constructor(path: string) {
    this.#path = path
  }

  async #load(): Promise<FileData> {
    try {
      return JSON.parse(await readFile(this.#path, "utf8")) as FileData
    } catch (e) {
      if ((e as NodeJS.ErrnoException).code === "ENOENT") return { nextId: 1, notes: [] }
      throw e
    }
  }

  async #save(data: FileData): Promise<void> {
    await writeFile(this.#path, JSON.stringify(data))
  }

  async create(input: NoteInput): Promise<Note> {
    const data = await this.#load()
    const note = { id: String(data.nextId++), title: input.title, body: input.body }
    data.notes.push(note)
    await this.#save(data)
    return note
  }

  async get(id: string): Promise<Note | undefined> {
    return (await this.#load()).notes.find((n) => n.id === id)
  }

  async list(): Promise<Note[]> {
    return (await this.#load()).notes.sort((a, b) => a.id.localeCompare(b.id))
  }

  async update(id: string, patch: Partial<NoteInput>): Promise<Note | undefined> {
    const data = await this.#load()
    const note = data.notes.find((n) => n.id === id)
    if (!note) return undefined
    if (patch.title !== undefined) note.title = patch.title
    if (patch.body !== undefined) note.body = patch.body
    await this.#save(data)
    return note
  }

  async remove(id: string): Promise<boolean> {
    const data = await this.#load()
    const i = data.notes.findIndex((n) => n.id === id)
    if (i === -1) return false
    data.notes.splice(i, 1)
    await this.#save(data)
    return true
  }
}

export type Request = { method: string; path: string; body?: unknown }
export type Response = { status: number; body?: unknown }

/**
 * A thin HTTP-style handler over any NoteRepo:
 * - `POST /notes` with `{ title, body }`: 201 and the note. 400 unless `title` is a string with
 *   non-whitespace content and `body` is a string.
 * - `GET /notes`: 200 and the list.
 * - `GET /notes/:id`: 200 and the note, 404 if unknown.
 * - `DELETE /notes/:id`: 204 with no body, 404 if unknown.
 * - Anything else: 405 for a known path with the wrong method, 404 otherwise.
 */
export function makeHandler(repo: NoteRepo): (req: Request) => Promise<Response> {
  return async ({ method, path, body }) => {
    if (path === "/notes") {
      if (method === "GET") return { status: 200, body: await repo.list() }
      if (method !== "POST") return { status: 405 }
      const input = body as Partial<NoteInput> | undefined
      if (typeof input?.title !== "string" || !input.title.trim() || typeof input.body !== "string") {
        return { status: 400, body: { error: "title and body are required" } }
      }
      return { status: 201, body: await repo.create({ title: input.title, body: input.body }) }
    }
    const id = /^\/notes\/([^/]+)$/.exec(path)?.[1]
    if (id === undefined) return { status: 404 }
    if (method === "GET") {
      const note = await repo.get(id)
      return note ? { status: 200, body: note } : { status: 404 }
    }
    if (method === "DELETE") return (await repo.remove(id)) ? { status: 204 } : { status: 404 }
    return { status: 405 }
  }
}
