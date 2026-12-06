import { Loader2 } from "lucide-react"
import { useEffect, useState } from "react"
import { Markdown } from "./Markdown"

type Output = { output_type: string; text?: string | string[]; data?: Record<string, string | string[]> }
type Cell = { cell_type: "markdown" | "code" | "raw"; source: string | string[]; outputs?: Output[] }
const join = (s: string | string[] | undefined) => (Array.isArray(s) ? s.join("") : s ?? "")

/** Read-only view of a Jupyter notebook (markdown, code and its saved outputs) or a plain code/text file. */
export function FileView({ url, notebook }: { url: string; notebook: boolean }) {
  const [text, setText] = useState<string | null>(null)
  const [error, setError] = useState<string | null>(null)
  useEffect(() => {
    setText(null), setError(null)
    fetch(url).then((r) => (r.ok ? r.text() : Promise.reject(`${r.status} ${r.statusText}`))).then(setText, (e) => setError(String(e)))
  }, [url])

  if (error) return <p className="p-4 text-sm text-destructive">Couldn't load the file: {error}</p>
  if (text === null) return <p className="flex items-center gap-2 p-4 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin" /> Loading…</p>
  if (!notebook) return <pre className="h-full overflow-auto p-4 font-mono text-xs">{text}</pre>

  let cells: Cell[]
  try {
    cells = JSON.parse(text).cells ?? []
  } catch {
    return <p className="p-4 text-sm text-destructive">Not a readable notebook.</p>
  }
  return (
    <div className="h-full space-y-3 overflow-auto p-4">
      {cells.map((c, i) =>
        c.cell_type === "markdown" ? (
          <Markdown key={i}>{join(c.source)}</Markdown>
        ) : (
          <div key={i} className="space-y-1">
            <pre className="overflow-x-auto rounded-md bg-muted p-3 font-mono text-xs">{join(c.source)}</pre>
            {c.outputs?.map((o, j) => {
              const png = o.data?.["image/png"]
              const out = join(o.text) || join(o.data?.["text/plain"])
              return png ? (
                <img key={j} alt="cell output" className="max-w-full rounded bg-white" src={`data:image/png;base64,${join(png).trim()}`} />
              ) : out ? (
                <pre key={j} className="max-h-60 overflow-auto px-3 font-mono text-[11px] text-muted-foreground">{out}</pre>
              ) : null
            })}
          </div>
        ),
      )}
    </div>
  )
}
