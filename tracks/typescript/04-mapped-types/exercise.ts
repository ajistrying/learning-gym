export type User = { id: string; name: string; email: string; age: number }

// TODO: derive each of these from User (or from T) instead of `any`. See lesson.md.
export type UserPatch = any
export type UserPreview = any
export type Validators<T> = any

export function updateUser(user: User, patch: UserPatch): User {
  throw new Error("not implemented")
}

export function toPreview(user: User): UserPreview {
  throw new Error("not implemented")
}

export function validate<T extends object>(value: T, validators: Validators<T>): any {
  throw new Error("not implemented")
}
