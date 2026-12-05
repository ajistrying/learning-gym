import { ExternalLink, Lightbulb, LibraryBig } from "lucide-react"
import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import type { Resource } from "@/lib/api"
import { Markdown } from "./Markdown"

/** Written hints, revealed one at a time only when you ask. Remembered per exercise. */
export function HintsCard({ id, hints }: { id: string; hints: string[] }) {
  const key = `hints:${id}`
  const [shown, setShown] = useState(0)
  useEffect(() => setShown(Number(localStorage.getItem(key) ?? 0)), [key])
  const reveal = (n: number) => (setShown(n), localStorage.setItem(key, String(n)))
  if (!hints.length) return null

  return (
    <section className="rounded-lg border bg-card p-4">
      <div className="mb-2 flex items-center gap-2 text-sm font-medium">
        <Lightbulb className="size-4 text-amber-500" /> Hints
        <span className="ml-auto text-xs font-normal text-muted-foreground">{shown}/{hints.length} revealed</span>
      </div>
      <ol className="space-y-2">
        {hints.slice(0, shown).map((h, i) => (
          <li key={i} className="flex gap-2 text-sm">
            <span className="font-mono text-xs text-muted-foreground">{i + 1}.</span>
            <Markdown className="prose-p:my-0">{h}</Markdown>
          </li>
        ))}
      </ol>
      <div className="mt-2 flex gap-2">
        {shown < hints.length && (
          <Button variant="outline" size="sm" onClick={() => reveal(shown + 1)}>
            {shown ? "Next hint" : "Show a hint"}
          </Button>
        )}
        {shown > 0 && <Button variant="ghost" size="sm" onClick={() => reveal(0)}>Hide</Button>}
      </div>
    </section>
  )
}

/** Free, vetted docs for this exercise's concepts. */
export function ResourcesCard({ resources }: { resources: Resource[] }) {
  if (!resources.length) return null
  return (
    <section className="rounded-lg border bg-card p-4">
      <div className="mb-2 flex items-center gap-2 text-sm font-medium">
        <LibraryBig className="size-4 text-sky-500" /> Read more
      </div>
      <ul className="space-y-2">
        {resources.map((r) => (
          <li key={r.url} className="text-sm">
            <a href={r.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 font-medium text-primary underline-offset-4 hover:underline">
              {r.title} <ExternalLink className="size-3" />
            </a>
            <span className="block text-xs text-muted-foreground">
              {new URL(r.url).hostname.replace(/^www\./, "")}{r.note ? ` · ${r.note}` : ""}
            </span>
          </li>
        ))}
      </ul>
    </section>
  )
}
