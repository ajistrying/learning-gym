# Rep: temporal coupling to a factory

```ts
const index = new SearchIndex()
index.setDocuments(docs)
index.build()          // forget this and search() throws at runtime
index.search("cli")
```

The class has **temporal coupling**: its methods only work when called in a particular order, and
nothing but a comment and a runtime `throw` enforces it. Its type even admits a half-built state
(`postings: Map | null`), so every method has to check for it. And `setDocuments` after `build`
silently leaves the index stale.

The refactoring: **make the object impossible to hold in an unready state**. A factory function takes
everything the object needs, does the setup, and returns something that is fully usable:

```ts
const index = createSearchIndex(docs)
index.search("cli")
```

No `null` field, no "not built" check, no setter to call in the wrong order. The returned type
(`SearchIndex = { readonly size: number; search(query: string): string[] }`) only exposes what's
valid to do with a ready index. A closure is the natural fit in TypeScript; a class with a
constructor that does all the work is fine too (*Replace Constructor with Factory Function* is
mainly about not exposing a half-made instance).

If the documents can change, build a **new** index: immutable snapshots are easier to reason about
than in-place rebuilds.

## Your task

In `exercise.ts`:

- export `createSearchIndex(docs: readonly Doc[]): SearchIndex` and `type SearchIndex` with a
  read-only `size` and `search(query: string): string[]`; single-term results are unchanged
  (case-insensitive, sorted ids);
- the index must not change if the caller mutates the input array afterwards;
- the file must not contain `setDocuments`, `build(` or the text `not built`;
- **new:** `search("npm install")` splits the query into words and returns the docs containing
  **all** of them; a blank query returns `[]`.

## How this connects

- **TS 13 (typestate builder)** solves the same problem when setup has many optional steps: the types
  only expose `build()` once the required steps are done. A factory is the simple case.
- **TS 09 (structural DI)**: a factory taking its dependencies as arguments is also how you inject them.
- In the Python track, the **temporal coupling** rep in *Refactoring reps* turns an
  `init()`-before-use class into a classmethod/function that returns a ready object.
