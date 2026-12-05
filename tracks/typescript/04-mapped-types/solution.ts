export type User = { id: string; name: string; email: string; age: number }

export type UserPatch = Partial<Omit<User, "id">>
export type UserPreview = Readonly<Pick<User, "id" | "name">>
export type Validators<T> = { [K in keyof T]: (value: T[K]) => string | null }

export function updateUser(user: User, patch: UserPatch): User {
  return { ...user, ...patch }
}

export function toPreview(user: User): UserPreview {
  return { id: user.id, name: user.name }
}

export function validate<T extends object>(value: T, validators: Validators<T>): Partial<Record<keyof T, string>> {
  const errors: Partial<Record<keyof T, string>> = {}
  for (const key in validators) {
    const message = validators[key](value[key])
    if (message !== null) errors[key] = message
  }
  return errors
}
