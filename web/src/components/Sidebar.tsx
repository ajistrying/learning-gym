import { ChevronRight, FolderKanban, LayoutDashboard, PanelLeft } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useEffect, useState } from "react"
import { NavLink, useLocation } from "react-router"
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible"
import { ScrollArea } from "@/components/ui/scroll-area"
import { allExercises, count } from "@/lib/api"
import { useProgress } from "@/lib/store"
import { cn } from "@/lib/utils"
import { ProgressLine } from "./ProgressLine"
import { StatusIcon } from "./StatusIcon"

export function Sidebar({ onToggle, className }: { onToggle: () => void; className?: string }) {
  const { tracks } = useProgress()
  const { pathname } = useLocation()
  const all = tracks.flatMap(allExercises)
  const overall = count(all)
  // Modules you've expanded stay expanded; the module of the open exercise always expands.
  const [open, setOpen] = useState<Set<string>>(new Set())
  const current = tracks.flatMap((t) => t.modules).find((m) => m.exercises.some((e) => pathname === `/ex/${e.id}`))?.title
  useEffect(() => {
    if (current) setOpen((s) => (s.has(current) ? s : new Set(s).add(current)))
  }, [current])
  const toggle = (title: string, on: boolean) =>
    setOpen((s) => {
      const n = new Set(s)
      if (on) n.add(title)
      else n.delete(title)
      return n
    })

  return (
    <aside className={cn("flex h-full w-72 max-w-[85vw] shrink-0 flex-col border-r bg-sidebar text-sidebar-foreground", className)}>
      <div className="space-y-3 border-b p-4">
        <div className="flex items-center justify-between">
          <NavLink to="/" className="flex items-center gap-2 font-semibold tracking-tight">
            <LayoutDashboard className="size-4" /> gym
          </NavLink>
          <Button variant="ghost" size="icon-sm" onClick={onToggle} aria-label="Hide navigation" title="Hide navigation">
            <PanelLeft />
          </Button>
        </div>
        <ProgressLine label="Overall" {...overall} />
      </div>
      <ScrollArea className="min-h-0 flex-1">
        <nav className="space-y-5 p-3">
          {tracks.map((t) => (
            <section key={t.id} className="space-y-2">
              <div className="px-1">
                <ProgressLine label={t.title} {...count(allExercises(t))} className="[&_span:first-child]:font-medium [&_span:first-child]:text-foreground" />
              </div>
              {t.modules.map((m) => {
                const c = count(m.exercises)
                return (
                  <Collapsible key={m.title} open={open.has(m.title)} onOpenChange={(o) => toggle(m.title, o)}>
                    <CollapsibleTrigger className="group flex w-full items-center gap-1.5 rounded-md px-1.5 py-1 text-left text-sm hover:bg-sidebar-accent">
                      <ChevronRight className="size-3.5 shrink-0 text-muted-foreground transition-transform group-data-[panel-open]:rotate-90" />
                      {m.project && <FolderKanban className="size-3.5 shrink-0 text-violet-500" />}
                      <span className="truncate">{m.title}</span>
                      <span className={cn("ml-auto text-xs tabular-nums text-muted-foreground", c.done === c.total && "text-emerald-600")}>
                        {c.done}/{c.total}
                      </span>
                    </CollapsibleTrigger>
                    <CollapsibleContent>
                      <ul className="ml-3 border-l py-1 pl-2">
                        {m.exercises.map((e, i) => (
                          <li key={e.id}>
                            <NavLink
                              to={`/ex/${e.id}`}
                              className={({ isActive }) =>
                                cn("flex items-center gap-2 rounded-md px-2 py-1 text-[13px] text-muted-foreground hover:bg-sidebar-accent hover:text-foreground",
                                  isActive && "bg-sidebar-accent font-medium text-foreground")}
                            >
                              <StatusIcon s={e} className="size-3.5" />
                              <span className="truncate">{m.project ? `${i + 1}. ` : ""}{e.title}</span>
                            </NavLink>
                          </li>
                        ))}
                      </ul>
                    </CollapsibleContent>
                  </Collapsible>
                )
              })}
            </section>
          ))}
        </nav>
      </ScrollArea>
    </aside>
  )
}
