// TODO(refactor): helpdesk routing keyed on bare strings. "urgent" is typed out in four places, a
// typo like "urgnt" compiles, and nothing tells you every place to update when a priority is added.
// Replace the magic strings with `as const` objects and literal-union types (see lesson.md).

export type Ticket = { id: number; priority: string; channel: string }

export function slaHours(priority: string): number {
  if (priority === "low") return 72
  if (priority === "normal") return 24
  if (priority === "urgent") return 4
  throw new Error("unknown priority: " + priority)
}

export function queueFor(ticket: Ticket): string {
  if (ticket.priority === "urgent") return "escalations"
  if (ticket.channel === "phone") return "voice"
  if (ticket.channel === "chat" && ticket.priority !== "low") return "live"
  return "general"
}

export function escalate(priority: string): string {
  if (priority === "low") return "normal"
  if (priority === "normal") return "urgent"
  return "urgent"
}
