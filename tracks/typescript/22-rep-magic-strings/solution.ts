export const Priority = { Low: "low", Normal: "normal", Urgent: "urgent", Critical: "critical" } as const
export type Priority = (typeof Priority)[keyof typeof Priority]

export const Channel = { Email: "email", Phone: "phone", Chat: "chat" } as const
export type Channel = (typeof Channel)[keyof typeof Channel]

export type Ticket = { id: number; priority: Priority; channel: Channel }

const SLA_HOURS = { low: 72, normal: 24, urgent: 4, critical: 1 } satisfies Record<Priority, number>
const NEXT = { low: Priority.Normal, normal: Priority.Urgent, urgent: Priority.Critical, critical: Priority.Critical } satisfies Record<Priority, Priority>

export function slaHours(priority: Priority): number {
  return SLA_HOURS[priority]
}

export function queueFor(ticket: Ticket): string {
  if (ticket.priority === Priority.Critical) return "oncall"
  if (ticket.priority === Priority.Urgent) return "escalations"
  if (ticket.channel === Channel.Phone) return "voice"
  if (ticket.channel === Channel.Chat && ticket.priority !== Priority.Low) return "live"
  return "general"
}

export function escalate(priority: Priority): Priority {
  return NEXT[priority]
}
