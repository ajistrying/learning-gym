import { ArrowUp, Loader2, Square, Trash2 } from "lucide-react"
import { useEffect, useImperativeHandle, useRef, useState, type Ref } from "react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"
import { Markdown } from "./Markdown"

type Msg = { role: "user" | "assistant"; content: string }
export type MentorHandle = { send: (text: string) => void }

const STARTERS = [
  "Give me a small hint",
  "Explain the core concept here",
  "Why is my test failing?",
  "Review my current code",
  "What would an interviewer ask next?",
]

/**
 * A multi-turn conversation with an engineering mentor about this exercise. It sees the lesson, your current
 * files and the latest test output on every turn, guides instead of giving answers, and remembers the
 * conversation per exercise (in this browser).
 */
export function MentorChat({ id, beforeSend, testOutput, ref }: {
  id: string
  beforeSend: () => Promise<void> // save the editor first, so the mentor sees your latest code
  testOutput: string
  ref?: Ref<MentorHandle>
}) {
  const key = `chat:${id}`
  const [msgs, setMsgs] = useState<Msg[]>([])
  const [draft, setDraft] = useState("")
  const [streaming, setStreaming] = useState(false)
  const abort = useRef<AbortController | null>(null)
  const bottom = useRef<HTMLDivElement>(null)

  useEffect(() => {
    abort.current?.abort()
    setMsgs(JSON.parse(localStorage.getItem(key) ?? "[]"))
  }, [key])
  useEffect(() => {
    bottom.current?.scrollIntoView({ block: "end" }) // newer browsers return a Promise; never return it as cleanup
  }, [msgs])

  const current = useRef(key)
  current.current = key
  // Writes go to the conversation they belong to, even if you switched exercises while a reply was streaming.
  const persistTo = (k: string, m: Msg[]) => {
    localStorage.setItem(k, JSON.stringify(m))
    if (current.current === k) setMsgs(m)
  }
  const persist = (m: Msg[]) => persistTo(key, m)

  const send = async (text: string) => {
    text = text.trim()
    if (!text || streaming) return
    const history: Msg[] = [...msgs, { role: "user", content: text }]
    persist([...history, { role: "assistant", content: "" }])
    setDraft(""), setStreaming(true)
    const k = key
    const ctrl = (abort.current = new AbortController())
    let reply = ""
    try {
      await beforeSend()
      const r = await fetch(`/api/exercise/${id}/chat`, {
        method: "POST", headers: { "Content-Type": "application/json" }, signal: ctrl.signal,
        body: JSON.stringify({ messages: history, test_output: testOutput }),
      })
      if (!r.ok || !r.body) throw new Error(`${r.status} ${r.statusText}`)
      const reader = r.body.getReader()
      const dec = new TextDecoder()
      for (;;) {
        const { done, value } = await reader.read()
        if (done) break
        reply += dec.decode(value, { stream: true })
        if (current.current === k) setMsgs([...history, { role: "assistant", content: reply }])
      }
    } catch (e) {
      if (!ctrl.signal.aborted) reply += `\n\n_Error: ${e}_`
    } finally {
      persistTo(k, [...history, { role: "assistant", content: reply || "_(stopped)_" }])
      setStreaming(false)
    }
  }

  useImperativeHandle(ref, () => ({ send }))

  return (
    <div className="flex h-full flex-col">
      <div className="min-h-0 flex-1 space-y-4 overflow-auto p-4">
        {msgs.length === 0 ? (
          <div className="space-y-3 text-sm text-muted-foreground">
            <p>
              Your engineering mentor. It sees the lesson, your current code and the latest test output, and it
              guides rather than hands over answers. Ask anything: concepts, trade-offs, why a test fails, how you'd
              explain it in an interview.
            </p>
            <div className="flex flex-wrap gap-1.5">
              {STARTERS.map((s) => (
                <button key={s} onClick={() => send(s)}
                  className="rounded-full border px-2.5 py-1 text-xs hover:bg-muted hover:text-foreground">{s}</button>
              ))}
            </div>
          </div>
        ) : (
          msgs.map((m, i) => (
            <div key={i} className={cn("flex", m.role === "user" && "justify-end")}>
              {m.role === "user" ? (
                <p className="max-w-[85%] whitespace-pre-wrap rounded-lg bg-primary px-3 py-2 text-sm text-primary-foreground">{m.content}</p>
              ) : m.content ? (
                <Markdown className="max-w-none">{m.content}</Markdown>
              ) : (
                <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin" /> Thinking…</p>
              )}
            </div>
          ))
        )}
        <div ref={bottom} />
      </div>
      <form className="flex shrink-0 items-end gap-2 border-t p-2" onSubmit={(e) => (e.preventDefault(), send(draft))}>
        {msgs.length > 0 && (
          <Button type="button" variant="ghost" size="icon" title="Clear conversation" aria-label="Clear conversation"
            disabled={streaming} onClick={() => persist([])}>
            <Trash2 />
          </Button>
        )}
        <textarea
          value={draft} rows={1} placeholder="Ask your mentor…" title="Enter to send, Shift+Enter for a new line"
          onChange={(e) => setDraft(e.target.value)}
          onKeyDown={(e) => { if (e.key === "Enter" && !e.shiftKey && !e.nativeEvent.isComposing) (e.preventDefault(), send(draft)) }}
          className="max-h-32 min-h-9 flex-1 resize-none rounded-md border bg-transparent px-3 py-2 text-sm outline-none focus-visible:ring-2 focus-visible:ring-ring/50"
        />
        {streaming ? (
          <Button type="button" size="icon" variant="outline" title="Stop" aria-label="Stop" onClick={() => abort.current?.abort()}><Square /></Button>
        ) : (
          <Button type="submit" size="icon" title="Send" aria-label="Send" disabled={!draft.trim()}><ArrowUp /></Button>
        )}
      </form>
    </div>
  )
}
