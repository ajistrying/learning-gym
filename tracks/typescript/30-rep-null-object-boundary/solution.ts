export type Profile = {
  readonly name: string
  readonly avatarUrl: string
  readonly city: string
  readonly country: string
}

export const GUEST: Profile = { name: "Guest", avatarUrl: "/img/default-avatar.png", city: "", country: "" }

const text = (v: unknown): string => (typeof v === "string" ? v : "")
const field = (obj: unknown, key: string): unknown =>
  typeof obj === "object" && obj !== null ? (obj as Record<string, unknown>)[key] : undefined

// The one place that knows the API can send null, missing or mistyped fields.
export function parseProfile(raw: unknown): Profile {
  if (typeof raw !== "object" || raw === null) return GUEST
  const emailName = text(field(raw, "email")).split("@")[0] ?? ""
  return {
    name: text(field(raw, "name")) || emailName || GUEST.name,
    avatarUrl: text(field(field(raw, "avatar"), "url")) || GUEST.avatarUrl,
    city: text(field(field(raw, "address"), "city")),
    country: text(field(field(raw, "address"), "country")),
  }
}

export function displayName(p: Profile): string {
  return p.name
}

export function avatarUrl(p: Profile): string {
  return p.avatarUrl
}

export function locationLine(p: Profile): string {
  if (p.country === "") return ""
  return p.city === "" ? p.country : `${p.city}, ${p.country}`
}

export function profileCard(p: Profile): string {
  const location = locationLine(p)
  return location === "" ? `${p.name} ${p.avatarUrl}` : `${p.name} (${location}) ${p.avatarUrl}`
}
