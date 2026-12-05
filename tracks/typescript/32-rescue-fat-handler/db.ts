// Read-only support file: the "database". Rows look like table rows: snake_case, ISO-string times.
export type UserRow = { id: string; name: string; role: "member" | "guest" | "admin" }
export type RoomRow = { id: string; name: string }
export type BookingRow = {
  id: number
  room_id: string
  user_id: string
  title: string
  starts_at: string
  ends_at: string
}

export type Db = {
  users: Map<string, UserRow>
  sessions: Map<string, string> // token -> user id
  rooms: Map<string, RoomRow>
  bookings: BookingRow[]
  nextBookingId: number
}

export function createDb(): Db {
  return { users: new Map(), sessions: new Map(), rooms: new Map(), bookings: [], nextBookingId: 1 }
}
