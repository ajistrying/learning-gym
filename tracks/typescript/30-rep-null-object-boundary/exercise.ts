// TODO(refactor): the profile card renders whatever the users API sent back, which may be null
// (logged out), missing fields, or nulls nested anywhere. So every view function re-checks
// everything. Parse once at the boundary into a fully-populated Profile (with a GUEST null object),
// and let the views trust it (see lesson.md).

export type ApiUser = {
  name?: string | null
  email?: string | null
  avatar?: { url?: string | null } | null
  address?: { city?: string | null; country?: string | null } | null
} | null | undefined

export function displayName(u: ApiUser): string {
  if (u && u.name) return u.name
  if (u && u.email) return u.email
  return "Guest"
}

export function avatarUrl(u: ApiUser): string {
  if (u && u.avatar && u.avatar.url) return u.avatar.url
  return "/img/default-avatar.png"
}

export function locationLine(u: ApiUser): string {
  if (u && u.address) {
    if (u.address.city && u.address.country) return `${u.address.city}, ${u.address.country}`
    if (u.address.country) return u.address.country
  }
  return ""
}

export function profileCard(u: ApiUser): string {
  const location = locationLine(u)
  return location ? `${displayName(u)} (${location}) ${avatarUrl(u)}` : `${displayName(u)} ${avatarUrl(u)}`
}
