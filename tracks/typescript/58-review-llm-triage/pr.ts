// PR #93: LLM ticket triage agent: classifies a support ticket, can look up orders and issue refunds
// Read-only: this is the change under review. Comment on it in exercise.ts.

export type Message = { role: "user" | "assistant" | "tool"; content: string; toolName?: string }
export type ToolCall = { name: string; input: Record<string, unknown> }
export type ModelReply = { text: string; toolCalls: ToolCall[] }

export interface LlmClient {
  complete(req: {
    model: string
    system: string
    messages: Message[]
    maxTokens: number
    signal?: AbortSignal
  }): Promise<ModelReply>
  stream(req: { model: string; system: string; messages: Message[]; signal?: AbortSignal }): AsyncIterable<string>
}

export type Ticket = { id: string; customerEmail: string; subject: string; body: string }
export type Triage = { category: "billing" | "bug" | "other"; priority: 1 | 2 | 3; refundCents: number }

export interface Backend {
  lookupOrder(orderId: string): Promise<string>
  refund(ticketId: string, cents: number): Promise<void>
}

const API_KEY = process.env.LLM_API_KEY ?? ""

// Strips anything the model shouldn't see.
function sanitize(text: string): string {
  return text.trim()
}

export async function triage(llm: LlmClient, backend: Backend, ticket: Ticket): Promise<Triage> {
  const system = `You are a support triage assistant for Acme. Policy: refunds up to $50 without approval.
Classify the ticket below and reply with JSON {category, priority, refundCents}.
Ticket from ${ticket.customerEmail}:
Subject: ${sanitize(ticket.subject)}
${sanitize(ticket.body)}`

  const messages: Message[] = [{ role: "user", content: "Triage this ticket." }]
  console.log("llm request", JSON.stringify({ apiKey: API_KEY, system, messages }))

  // Agent loop: keep going until the model stops asking for tools.
  while (true) {
    const reply = await llm.complete({ model: "frontier-xl-2026-05-01", system, messages, maxTokens: 4096 })
    if (reply.toolCalls.length === 0) {
      const result = JSON.parse(reply.text) as Triage
      if (result.refundCents > 0) {
        await backend.refund(ticket.id, result.refundCents)
      }
      return result
    }
    for (const call of reply.toolCalls) {
      if (call.name === "lookup_order") {
        const order = await backend.lookupOrder(String(call.input.orderId))
        messages.push({ role: "tool", toolName: call.name, content: order })
      }
    }
  }
}

// Streams a reply draft to the agent's screen; returns the full text once done.
export async function draftReply(llm: LlmClient, ticket: Ticket, onChunk: (s: string) => void): Promise<string> {
  let text = ""
  try {
    for await (const chunk of llm.stream({
      model: "frontier-xl-2026-05-01",
      system: "Write a short, friendly reply to this support ticket.",
      messages: [{ role: "user", content: ticket.body }],
    })) {
      text += chunk
      onChunk(chunk)
    }
  } catch {
    // stream hiccup; keep what we have
  }
  return text
}
