import { ArrowRight, FolderKanban, RotateCcw } from "lucide-react"
import { Link, useNavigate } from "react-router"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card"
import { ProgressLine } from "@/components/ProgressLine"
import { allExercises, api, byGroup, count, moduleKey, type Module } from "@/lib/api"
import { useProgress } from "@/lib/store"
import { cn } from "@/lib/utils"

/** A project shown as a row of segments, one per part, so you can see where you are in the build. */
function ProjectSteps({ m }: { m: Module }) {
  return (
    <div className="space-y-1.5">
      <div className="flex items-center gap-1.5 text-xs">
        <FolderKanban className="size-3.5 text-violet-500" />
        <span className="font-medium">{m.title.replace(/^Project:\s*/, "")}</span>
        <span className="ml-auto tabular-nums text-muted-foreground">
          {count(m.exercises).done}/{m.exercises.length}
        </span>
      </div>
      <div className="flex gap-1">
        {m.exercises.map((e, i) => (
          <Link
            key={e.id}
            to={`/ex/${e.id}`}
            title={`${i + 1}. ${e.title}`}
            className={cn("h-2 flex-1 rounded-full bg-muted transition-colors hover:bg-muted-foreground/40",
              e.solved && "bg-violet-500 hover:bg-violet-600", e.review_due && "bg-amber-400")}
          />
        ))}
      </div>
    </div>
  )
}

export function Dashboard() {
  const { tracks, error } = useProgress()
  const navigate = useNavigate()
  const all = tracks.flatMap(allExercises)
  const due = all.filter((e) => e.review_due)

  const go = async (track?: string) => {
    const { id } = await api.next(track)
    if (id) navigate(`/ex/${id}`)
  }

  if (error) return <p className="p-8 text-destructive">Can't reach the gym server: {error}</p>

  return (
    <div className="mx-auto max-w-5xl space-y-8 p-4 sm:p-8">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div className="space-y-1">
          <h1 className="text-2xl font-semibold tracking-tight">Keep going.</h1>
          <p className="text-sm text-muted-foreground">
            Learn → predict → do → check → review → resurface.
          </p>
        </div>
        <Button onClick={() => go()}>
          {due.length ? "Start reviews" : "Continue"} <ArrowRight />
        </Button>
      </header>

      <Card>
        <CardContent className="space-y-4">
          <ProgressLine label="Everything" {...count(all)} />
          {due.length > 0 && (
            <div className="flex flex-wrap items-center gap-2 text-sm">
              <RotateCcw className="size-4 text-amber-500" />
              <span>{due.length} due for review:</span>
              {due.slice(0, 8).map((e) => (
                <Link key={e.id} to={`/ex/${e.id}`}>
                  <Badge variant="outline">{e.title}</Badge>
                </Link>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      <div className="grid gap-6 md:grid-cols-2">
        {tracks.map((t) => {
          const lessons = t.modules.filter((m) => !m.project)
          const projects = t.modules.filter((m) => m.project)
          return (
            <Card key={t.id}>
              <CardHeader>
                <CardTitle>{t.title}</CardTitle>
                <CardDescription>{t.blurb}</CardDescription>
              </CardHeader>
              <CardContent className="space-y-5">
                <ProgressLine {...count(allExercises(t))} />
                {byGroup(lessons).map(({ group, modules }) => (
                  <div key={group ?? ""} className={cn("space-y-2.5", group && "border-t pt-4")}>
                    {group && <ProgressLine label={group} {...count(modules.flatMap((m) => m.exercises))}
                      className="[&_span:first-child]:text-sm [&_span:first-child]:font-medium [&_span:first-child]:text-foreground" />}
                    <div className={cn("space-y-2.5", group && "border-l pl-3")}>
                      {modules.map((m) => <ProgressLine key={moduleKey(m)} label={m.title} {...count(m.exercises)} />)}
                    </div>
                  </div>
                ))}
                {projects.length > 0 && <div className="space-y-3 border-t pt-4">{projects.map((m) => <ProjectSteps key={moduleKey(m)} m={m} />)}</div>}
                <Button variant="outline" size="sm" className="w-full" onClick={() => go(t.id)}>
                  Next in {t.title} <ArrowRight />
                </Button>
              </CardContent>
            </Card>
          )
        })}
      </div>
    </div>
  )
}
