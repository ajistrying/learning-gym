import { ArrowLeft, ArrowRight, CheckCircle2, Circle, Code2, ExternalLink, FileText, Globe, Loader2, NotebookText, PlayCircle } from "lucide-react"
import { useEffect, useState, type MouseEvent } from "react"
import { Link, useNavigate, useParams } from "react-router"
import { toast } from "sonner"
import { Button } from "@/components/ui/button"
import { ResizableHandle, ResizablePanel, ResizablePanelGroup } from "@/components/ui/resizable"
import { FileView } from "@/components/FileView"
import { StatusIcon } from "@/components/StatusIcon"
import { api, type CourseSession } from "@/lib/api"
import { useProgress } from "@/lib/store"
import { useMedia } from "@/lib/theme"
import { cn } from "@/lib/utils"

const ICONS = { video: PlayCircle, pdf: FileText, notebook: NotebookText, code: Code2, html: Globe, link: ExternalLink }

/** A course item: what it is and its materials on the left; the chosen video (streamed from YouTube), PDF, notebook or file on the right. */
export function CoursePage() {
  const { track, course, slug } = useParams()
  const id = `${track}/${course}/${slug}`
  const navigate = useNavigate()
  const { tracks, reload } = useProgress()
  const [s, setS] = useState<CourseSession | null>(null)
  const [error, setError] = useState<string | null>(null)
  const [sel, setSel] = useState<string | null>(null)
  const [busy, setBusy] = useState(false)
  const stacked = !useMedia("(min-width: 768px)")

  useEffect(() => {
    setS(null), setError(null)
    api.session(id).then((x) => {
      const all = Object.entries(x.resources)
      setS(x)
      setSel((all.find(([, r]) => r.type === "video") ?? all.find(([, r]) => r.type === "pdf") ?? all[0])?.[0] ?? null)
    }, (e) => setError(String(e)))
  }, [id])

  const t = tracks.find((t) => t.id === track)
  const mod = t?.modules.find((m) => m.exercises.some((e) => e.id === id))
  const flat = t?.modules.flatMap((m) => m.exercises) ?? []
  const at = flat.findIndex((e) => e.id === id)
  const prev = flat[at - 1], next = flat[at + 1]
  const live = flat[at] ?? s

  if (error) return <p className="p-8 text-destructive">{error}</p>
  if (!s) return <div className="flex h-full items-center justify-center text-muted-foreground"><Loader2 className="animate-spin" /></div>

  const open = (path: string) => window.open(s.library + path, "_blank", "noopener")
  // The importer's links: #res/<key> opens a resource in the viewer, #page/<slug> another item of this course.
  const onClick = (e: MouseEvent) => {
    const a = (e.target as HTMLElement).closest("a")
    const href = a?.getAttribute("href")
    if (!href) return
    if (/^https?:/.test(href)) return void (e.preventDefault(), window.open(href, "_blank", "noopener"))
    e.preventDefault()
    const [kind, ...rest] = href.slice(1).split("/")
    const target = rest.join("/")
    const r = s.resources[target]
    if (kind === "res" && r) setSel(target)
    else if (kind === "page") navigate(`/ex/${track}/${course}/${target}`)
  }

  const toggleDone = async () => {
    setBusy(true)
    try {
      const done = !live?.solved
      await api.markDone(id, done)
      await reload()
      if (done) toast.success("Marked done", next ? { action: { label: "Next session", onClick: () => navigate(`/ex/${next.id}`) } } : undefined)
    } catch (e) {
      toast.error(String(e))
    } finally {
      setBusy(false)
    }
  }

  const shown = sel ? s.resources[sel] : undefined
  const items = Object.entries(s.resources)
  const viewer = (
    <div className="flex h-full flex-col">
      {items.length > 0 && (
        <div className="flex shrink-0 gap-1 overflow-x-auto border-b p-1.5" role="tablist" aria-label="Videos and documents">
          {items.map(([k, r]) => (
            <button key={k} role="tab" aria-selected={k === sel} onClick={() => setSel(k)} title={r.title}
              className={cn("flex max-w-56 shrink-0 items-center gap-1.5 rounded-md px-2 py-1 text-xs text-muted-foreground hover:bg-muted hover:text-foreground",
                k === sel && "bg-muted font-medium text-foreground")}>
              {(() => { const Icon = ICONS[r.type]; return <Icon className="size-3.5 shrink-0" /> })()}
              <span className="truncate">{r.title}</span>
            </button>
          ))}
        </div>
      )}
      <div className="min-h-0 flex-1 bg-muted/30">
        {shown?.type === "video" ? (
          <div className="flex h-full items-start justify-center overflow-auto p-3">
            <iframe key={sel} title={shown.title} className="aspect-video w-full max-w-5xl rounded-md border bg-black"
              src={`https://www.youtube-nocookie.com/embed/${shown.youtube}?rel=0${shown.start != null ? `&start=${shown.start}` : ""}${shown.end != null ? `&end=${shown.end}` : ""}`}
              allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowFullScreen />
          </div>
        ) : shown?.type === "link" ? (
          <div className="space-y-3 p-6 text-sm">
            <p className="text-muted-foreground">This one lives on another site.</p>
            <Button onClick={() => window.open(shown.url, "_blank", "noopener")}><ExternalLink /> {shown.title}</Button>
          </div>
        ) : shown ? (
          <div className="flex h-full flex-col">
            <div className="min-h-0 flex-1">
              {shown.type === "pdf" ? (
                <iframe key={sel} title={shown.title} src={s.library + shown.file} className="h-full w-full" />
              ) : shown.type === "html" ? (
                // the repo's slide decks need their own page (reveal.js breaks inside a sandboxed frame)
                <div className="space-y-3 p-6 text-sm">
                  <p className="text-muted-foreground">A slide deck. It opens in its own tab; use the arrow keys to step through it.</p>
                  <Button onClick={() => open(shown.file)}><ExternalLink /> Open {shown.title}</Button>
                </div>
              ) : (
                <FileView key={sel} url={s.library + shown.file} notebook={shown.type === "notebook"} />
              )}
            </div>
            <div className="flex shrink-0 justify-end gap-3 border-t px-3 py-1 text-xs text-muted-foreground">
              <button onClick={() => open(shown.file)} className="flex items-center gap-1 hover:text-foreground"><ExternalLink className="size-3" /> Open in a new tab</button>
              <a href={shown.github} target="_blank" rel="noopener" className="flex items-center gap-1 hover:text-foreground"><Code2 className="size-3" /> On GitHub</a>
            </div>
          </div>
        ) : (
          <p className="p-6 text-sm text-muted-foreground">Nothing to show for this item.</p>
        )}
      </div>
    </div>
  )

  return (
    <div className="flex h-full flex-col">
      <header className="shrink-0 space-y-3 border-b px-4 py-3 md:px-5">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <div className="min-w-0 space-y-0.5">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Link to="/" className="hover:text-foreground">{t?.title}</Link>
              <span>/</span>
              <span>{s.group}</span>
              <span>/</span>
              <span>{s.module}</span>
              {mod && <span>· {mod.exercises.findIndex((e) => e.id === id) + 1} of {mod.exercises.length}</span>}
            </div>
            <h1 className="flex items-center gap-2 text-lg font-semibold tracking-tight">
              <StatusIcon s={live ?? s} /> {s.title}
            </h1>
          </div>
          <div className="ml-auto flex flex-wrap items-center gap-2">
            {prev && (
              <Button variant="ghost" size="sm" onClick={() => navigate(`/ex/${prev.id}`)} title={prev.title}>
                <ArrowLeft /> <span className="hidden xl:inline">Previous</span>
              </Button>
            )}
            <Button size="sm" variant={live?.solved ? "outline" : "default"} onClick={toggleDone} disabled={busy}>
              {busy ? <Loader2 className="animate-spin" /> : live?.solved ? <CheckCircle2 className="text-emerald-500" /> : <Circle />}
              {live?.solved ? "Done" : "Mark done"}
            </Button>
            {next && (
              <Button variant="ghost" size="sm" onClick={() => navigate(`/ex/${next.id}`)} title={next.title}>
                <span className="hidden xl:inline">Next</span> <ArrowRight />
              </Button>
            )}
          </div>
        </div>
        {mod && (
          <div className="flex gap-1" aria-label={`${mod.title} progress`}>
            {mod.exercises.map((e, i) => (
              <Link key={e.id} to={`/ex/${e.id}`} title={`${i + 1}. ${e.title}`}
                className={cn("h-1.5 flex-1 rounded-full bg-muted hover:bg-muted-foreground/40", e.solved && "bg-emerald-500",
                  e.id === id && "ring-2 ring-primary/40 ring-offset-1 ring-offset-background")} />
            ))}
          </div>
        )}
      </header>

      <ResizablePanelGroup key={stacked ? "v" : "h"} orientation={stacked ? "vertical" : "horizontal"} className="min-h-0 flex-1">
        {stacked && <><ResizablePanel defaultSize="45" minSize="20">{viewer}</ResizablePanel><ResizableHandle withHandle /></>}
        <ResizablePanel defaultSize={stacked ? "55" : "38"} minSize="20">
          <div className="h-full overflow-auto p-4 md:p-5">
            {/* generated by courses.py from the course repo; text is escaped there */}
            <div onClick={onClick} dangerouslySetInnerHTML={{ __html: s.html }}
              className="prose prose-sm prose-neutral max-w-none dark:prose-invert prose-headings:tracking-tight prose-img:inline-block prose-img:my-1 prose-table:my-2 [&_td]:align-top [&_td_img]:min-w-24" />
            <p className="mt-6 border-t pt-3 text-xs text-muted-foreground">
              From the course&apos;s public repository (see its license). Videos stream from YouTube; notes, notebooks and PDFs are served from your local library/.
            </p>
          </div>
        </ResizablePanel>
        {!stacked && <><ResizableHandle withHandle /><ResizablePanel defaultSize="62" minSize="30">{viewer}</ResizablePanel></>}
      </ResizablePanelGroup>
    </div>
  )
}
