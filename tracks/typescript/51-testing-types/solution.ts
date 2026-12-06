import { Emitter, groupBy, pick } from "./impl.ts"

/** true only if A and B are the same type (any included: Equal<any, string> is false). */
type Equal<A, B> = (<G>() => G extends A ? 1 : 2) extends (<G>() => G extends B ? 1 : 2) ? true : false
/** Compiles only when T is `true`. */
type Expect<T extends true> = T

type User = { id: number; name: string; role: "admin" | "user" }

// Never called: the function only exists so the checks below have values to inspect.
export function typeTests(user: User, users: User[]) {
  // pick: exactly the chosen keys, and only real keys
  const idAndName = pick(user, "id", "name")
  type _pickResult = Expect<Equal<typeof idAndName, { id: number; name: string }>>
  // @ts-expect-error "email" is not a key of User
  pick(user, "email")

  // groupBy: keys are exactly the possible roles, and each group may be missing
  const byRole = groupBy(users, (u) => u.role)
  type _groupKeys = Expect<Equal<keyof typeof byRole, "admin" | "user">>
  type _groupValue = Expect<Equal<typeof byRole.admin, User[] | undefined>>

  // Emitter: declared names only, payloads checked both ways
  const events = new Emitter<{ login: { userId: string }; logout: undefined }>()
  events.on("login", (payload) => {
    type _handlerPayload = Expect<Equal<typeof payload, { userId: string }>>
  })
  // @ts-expect-error "logn" is not a declared event
  events.on("logn", () => {})
  events.emit("login", { userId: "u1" })
  // @ts-expect-error login's payload must be { userId: string }
  events.emit("login", 42)
}
