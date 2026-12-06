// Write TYPE-level tests for ./impl.ts (read impl.ts for the spec; don't edit it).
//
// Nothing here runs. `gym check` type-checks this file against impl.ts (it must compile) and against
// planted variants whose runtime code is identical but whose TYPES are looser or wrong. Each variant
// must make this file fail to compile: an Expect<Equal<...>> that no longer holds, or a
// `// @ts-expect-error` line that suddenly has no error.
import { Emitter, groupBy, pick } from "./impl.ts"

/** true only if A and B are the same type (any included: Equal<any, string> is false). */
type Equal<A, B> = (<G>() => G extends A ? 1 : 2) extends (<G>() => G extends B ? 1 : 2) ? true : false
/** Compiles only when T is `true`. */
type Expect<T extends true> = T

type User = { id: number; name: string; role: "admin" | "user" }

// Never called: the function only exists so the checks below have values to inspect.
export function typeTests(user: User, users: User[]) {
  const idAndName = pick(user, "id", "name")
  type _pickResult = Expect<Equal<typeof idAndName, { id: number; name: string }>>

  // TODO: pick with a key User doesn't have (// @ts-expect-error on the line above it),
  // groupBy's keys and value types, Emitter's event names, payloads and handler parameters.
}
