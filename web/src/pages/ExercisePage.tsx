import { ArrowRight, BookOpenCheck, CheckCircle2, FolderKanban, Loader2, MessageSquareText, Play, RotateCcw, Sparkles, XCircle } from "lucide-react"
import { useCallback, useEffect, useRef, useState } from "react"
import { Link, useNavigate, useParams } from "react-router"
import { toast } from "sonner"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from "@/components/ui/dialog"
import { ResizableHandle, ResizablePanel, ResizablePanelGroup } from "@/components/ui/resizable"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { CodeEditor } from "@/components/CodeEditor"
import { Markdown } from "@/components/Markdown"
import { PredictCard } from "@/components/PredictCard"
import { StatusIcon } from "@/components/StatusIcon"
import { HintsCard, ResourcesCard } from "@/components/LearningAids"
import { TimerButton, useTimer } from "@/components/Timer"
import { api, type CheckResult, type Exercise } from "@/lib/api"
import { useProgress } from "@/lib/store"
import { useMedia } from "@/lib/theme"
import { cn } from "@/lib/utils"

export function ExercisePage() {
  const { track, slug } = useParams()
  const id = `${track}/${slug}`
  const navigate = useNavigate()
  const { tracks, reload } = useProgress()
  const [ex, setEx] = useState<Exercise | null>(null)
  const [loadError, setLoadError] = useState<string | null>(null)
  const [code, setCode] = useState("")
  const [busy, setBusy] = useState<null | "check" | "hint" | "review" | "reset">(null)
  const [result, setResult] = useState<CheckResult | null>(null)
  const [tutorText, setTutorText] = useState("")
  const [tab, setTab] = useState("results")
  const [passed, setPassed] = useState<CheckResult | null>(null)
  const [revealed, setRevealed] = useState(false)
  const [reference, setReference] = useState<{ name: string; content: string } | null>(null)
  const dirty = useRef(false)
  const timer = useTimer(id)
  const stacked = !useMedia("(min-width: 768px)") // phones: lesson above the editor instead of beside it

  const load = useCallback(async () => {
    setEx(null), setLoadError(null), setResult(null), setTutorText(""), setTab("results"), setReference(null)
    try {
      const e = await api.exercise(id)
      setEx(e)
      setCode(e.files.find((f) => f.editable)?.content ?? "")
    } catch (err) {
      setLoadError(String(err))
    }
  }, [id])
  useEffect(() => void load(), [load])

  // Autosave shortly after you stop typing.
  useEffect(() => {
    if (!dirty.current || !ex) return
    const t = setTimeout(() => api.save(id, code).then(() => (dirty.current = false)), 600)
    return () => clearTimeout(t)
  }, [code, id, ex])

  const save = async () => {
    if (ex) await api.save(id, code)
    dirty.current = false
  }

  // Where this exercise sits: its module (or project) and the next exercise in order.
  const t = tracks.find((t) => t.id === track)
  const mod = t?.modules.find((m) => m.exercises.some((e) => e.id === id))
  const flat = tracks.flatMap((t) => t.modules.flatMap((m) => m.exercises))
  const nextId = flat[flat.findIndex((e) => e.id === id) + 1]?.id
  const partNo = mod ? mod.exercises.findIndex((e) => e.id === id) + 1 : 0
  const live = flat.find((e) => e.id === id) // status from the shared store, so it updates right after a check

  const check = async () => {
    setBusy("check")
    try {
      await save()
      const r = await api.check(id)
      setResult(r), setTab("results")
      await reload()
      if (r.ok) timer.stop(), setPassed(r), setRevealed(false)
    } catch (e) {
      toast.error(String(e))
    } finally {
      setBusy(null)
    }
  }

  const tutor = async (mode: "hint" | "review") => {
    setBusy(mode), setTab("tutor"), setTutorText("")
    try {
      await save()
      setTutorText((await api.tutor(id, mode)).text)
    } catch (e) {
      setTutorText(`**Error:** ${e}`)
    } finally {
      setBusy(null)
    }
  }

  const showReference = async () => {
    setTab("reference")
    if (!reference) setReference(await api.solution(id).catch((e) => ({ name: "", content: String(e) })))
  }

  const reset = async () => {
    if (!confirm("Throw away your code and start from the stub?")) return
    setBusy("reset")
    await api.reset(id).catch((e) => toast.error(String(e)))
    setBusy(null)
    load()
  }

  if (loadError) return <p className="p-8 text-destructive">{loadError}</p>
  if (!ex) return <div className="flex h-full items-center justify-center text-muted-foreground"><Loader2 className="animate-spin" /></div>

  const output = (
    <Tabs value={tab} onValueChange={(v) => setTab(String(v))} className="flex h-full flex-col gap-0">
      <div className="flex shrink-0 items-center border-b px-2">
        <TabsList variant="line">
          <TabsTrigger value="results">
            {result ? (result.ok ? <CheckCircle2 className="text-emerald-500" /> : <XCircle className="text-rose-500" />) : null}
            Test results
          </TabsTrigger>
          <TabsTrigger value="tutor">
            <Sparkles /> Tutor
          </TabsTrigger>
          {live?.solved && !live.review_due && (
            <TabsTrigger value="reference" onClick={showReference}>
              <BookOpenCheck /> Reference
            </TabsTrigger>
          )}
        </TabsList>
      </div>
      <TabsContent value="results" className="min-h-0 flex-1 overflow-auto p-3">
        {result ? (
          <pre className={cn("whitespace-pre-wrap font-mono text-xs", result.ok ? "text-emerald-600" : "text-foreground")}>
            {result.ok ? `✓ Passed. Next review in ${result.next_review_days} day(s).\n\n` : ""}
            {result.output}
          </pre>
        ) : (
          <p className="text-sm text-muted-foreground">Run the tests to see results here.</p>
        )}
      </TabsContent>
      <TabsContent value="reference" className="min-h-0 flex-1 overflow-auto p-3">
        {reference ? (
          <>
            <p className="mb-2 text-xs text-muted-foreground">
              One reasonable answer ({reference.name}), not the only one. Compare the design, not just the result.
            </p>
            <pre className="whitespace-pre-wrap rounded-md bg-muted p-3 font-mono text-xs">{reference.content}</pre>
          </>
        ) : (
          <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin" /> Loading…</p>
        )}
      </TabsContent>
      <TabsContent value="tutor" className="min-h-0 flex-1 overflow-auto p-4">
        {busy === "hint" || busy === "review" ? (
          <p className="flex items-center gap-2 text-sm text-muted-foreground"><Loader2 className="size-4 animate-spin" /> Thinking…</p>
        ) : tutorText ? (
          <Markdown>{tutorText}</Markdown>
        ) : (
          <p className="text-sm text-muted-foreground">Stuck? The written hints under the lesson come first. Ask the tutor for a nudge about your actual code, or, once it passes, for a design review.</p>
        )}
      </TabsContent>
    </Tabs>
  )

  return (
    <div className="flex h-full flex-col">
      {/* header: where am I, what is this, actions */}
      <header className="shrink-0 space-y-3 border-b px-4 py-3 md:px-5">
        <div className="flex flex-wrap items-center gap-x-4 gap-y-2">
          <div className="min-w-0 space-y-0.5">
            <div className="flex items-center gap-1.5 text-xs text-muted-foreground">
              <Link to="/" className="hover:text-foreground">{t?.title}</Link>
              <span>/</span>
              {mod?.project && <FolderKanban className="size-3 text-violet-500" />}
              <span>{mod?.title}</span>
              {mod && <span>· {mod.project ? "part" : "exercise"} {partNo} of {mod.exercises.length}</span>}
            </div>
            <h1 className="flex items-center gap-2 text-lg font-semibold tracking-tight">
              <StatusIcon s={live ?? ex} /> {ex.title}
            </h1>
          </div>
          <div className="ml-auto flex flex-wrap items-center gap-2">
            <TimerButton timer={timer} minutes={ex.minutes} />
            <Button variant="ghost" size="sm" onClick={reset} disabled={!!busy} title="Reset">
              <RotateCcw /> <span className="hidden xl:inline">Reset</span>
            </Button>
            <Button variant="outline" size="sm" onClick={() => tutor("hint")} disabled={!!busy} title="Ask the AI tutor for a nudge about your code">
              <MessageSquareText /> <span className="hidden xl:inline">Ask tutor</span>
            </Button>
            <Button variant="outline" size="sm" onClick={() => tutor("review")} disabled={!!busy} title="Design review">
              <Sparkles /> <span className="hidden xl:inline">Review</span>
            </Button>
            <Button size="sm" onClick={check} disabled={!!busy}>
              {busy === "check" ? <Loader2 className="animate-spin" /> : <Play />} Run tests
            </Button>
            {nextId && (
              <Button variant="ghost" size="sm" onClick={() => navigate(`/ex/${nextId}`)}>
                <span className="hidden xl:inline">Next</span> <ArrowRight />
              </Button>
            )}
          </div>
        </div>
        {mod && (
          <div className="flex gap-1" aria-label={`${mod.title} progress`}>
            {mod.exercises.map((e, i) => (
              <Link key={e.id} to={`/ex/${e.id}`} title={`${i + 1}. ${e.title}`}
                className={cn("h-1.5 flex-1 rounded-full bg-muted hover:bg-muted-foreground/40",
                  e.solved && (mod.project ? "bg-violet-500" : "bg-emerald-500"), e.review_due && "bg-amber-400",
                  e.id === id && "ring-2 ring-primary/40 ring-offset-1 ring-offset-background")} />
            ))}
          </div>
        )}
      </header>

      {(live ?? ex).review_due && (
        <div className="flex items-center gap-3 border-b bg-amber-500/10 px-5 py-2 text-sm">
          <RotateCcw className="size-4 text-amber-600" />
          <span>Review due. Solve it again from a blank slate, from memory.</span>
          <Button size="sm" variant="outline" className="ml-auto" onClick={reset}>Start from blank</Button>
        </div>
      )}

      <ResizablePanelGroup key={stacked ? "v" : "h"} orientation={stacked ? "vertical" : "horizontal"} className="min-h-0 flex-1">
        <ResizablePanel defaultSize={stacked ? "35" : "40"} minSize="15">
          <div className="h-full space-y-5 overflow-auto p-4 md:p-5">
            {ex.concepts.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {ex.concepts.map((c) => <Badge key={c} variant="secondary" className="font-mono text-[11px]">{c}</Badge>)}
              </div>
            )}
            {ex.predict && <PredictCard id={id} p={ex.predict} />}
            <Markdown>{ex.lesson}</Markdown>
            <HintsCard id={id} hints={ex.hints} />
            <ResourcesCard resources={ex.resources} />
          </div>
        </ResizablePanel>
        <ResizableHandle withHandle />
        <ResizablePanel defaultSize={stacked ? "65" : "60"} minSize="30">
          <ResizablePanelGroup orientation="vertical">
            <ResizablePanel defaultSize="65" minSize="20">
              <CodeEditor exerciseId={id} files={ex.files} value={code}
                onChange={(v) => ((dirty.current = true), setCode(v))} onRun={check}
                onSave={() => save().then(() => toast.success("Saved"))} />
            </ResizablePanel>
            <ResizableHandle withHandle />
            <ResizablePanel defaultSize="35" minSize="10">{output}</ResizablePanel>
          </ResizablePanelGroup>
        </ResizablePanel>
      </ResizablePanelGroup>

      <Dialog open={!!passed} onOpenChange={(o) => !o && setPassed(null)}>
        <DialogContent>
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2">
              <CheckCircle2 className="text-emerald-500" /> Passed
            </DialogTitle>
            <DialogDescription>
              {mod && `${mod.title}: ${mod.exercises.filter((e) => e.solved).length}/${mod.exercises.length} done. `}
              {timer.started && `Time: ${timer.fmt(timer.elapsed)}${ex.minutes ? ` (target ${ex.minutes} min)` : ""}. `}
              Next review in {passed?.next_review_days} day(s).
            </DialogDescription>
          </DialogHeader>
          {ex.followup && (
            <div className="space-y-2 text-sm">
              <p className="font-medium">Before moving on: {ex.followup.question}</p>
              <textarea className="min-h-20 w-full rounded-md border bg-transparent p-2 text-sm" placeholder="Answer in your own words…" />
              {revealed ? (
                <p className="rounded-md bg-muted p-3 text-muted-foreground"><span className="font-medium text-foreground">Reference: </span>{ex.followup.answer}</p>
              ) : (
                <Button variant="outline" size="sm" onClick={() => setRevealed(true)}>Show model answer</Button>
              )}
            </div>
          )}
          <DialogFooter>
            <Button variant="outline" onClick={() => (setPassed(null), showReference())}>
              <BookOpenCheck /> Reference solution
            </Button>
            <Button variant="outline" onClick={() => (setPassed(null), tutor("review"))}>
              <Sparkles /> Get a review
            </Button>
            {nextId && (
              <Button onClick={() => (setPassed(null), navigate(`/ex/${nextId}`))}>
                Next exercise <ArrowRight />
              </Button>
            )}
          </DialogFooter>
        </DialogContent>
      </Dialog>
    </div>
  )
}
