import { ChevronRight, FolderKanban, LayoutDashboard, PanelLeft } from "lucide-react"
import { Button } from "@/components/ui/button"
import { useEffect, useState } from "react"
import { NavLink, useLocation } from "react-router"
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible"
import { ScrollArea } from "@/components/ui/scroll-area"
import { allExercises, byGroup, count, moduleKey, type Module } from "@/lib/api"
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
  const currentMod = tracks.flatMap((t) => t.modules).find((m) => m.exercises.some((e) => pathname === `/ex/${e.id}`))
  const current = currentMod && moduleKey(currentMod)
  useEffect(() => {
    if (current) setOpen((s) => (s.has(current) ? s : new Set(s).add(current)))
  }, [current])
  // Tracks start expanded; the ones you collapse stay collapsed (remembered), except the one you're working in.
  const [shut, setShut] = useState<Set<string>>(() => new Set(JSON.parse(localStorage.getItem("sidebar:collapsed") ?? "[]")))
  const currentTrack = pathname.split("/")[2]
  const toggleTrack = (id: string, on: boolean) =>
    setShut((s) => {
      const n = new Set(s)
      if (on) n.delete(id)
      else n.add(id)
      localStorage.setItem("sidebar:collapsed", JSON.stringify([...n]))
      return n
    })
  const currentGroup = currentMod?.group && `${currentTrack}/${currentMod.group}`
  useEffect(() => {
    for (const k of [currentTrack, currentGroup]) if (k && shut.has(k)) toggleTrack(k, true)
  }, [currentTrack, currentGroup]) // eslint-disable-line react-hooks/exhaustive-deps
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
            <Collapsible key={t.id} open={!shut.has(t.id)} onOpenChange={(o) => toggleTrack(t.id, o)} render={<section />}>
              <CollapsibleTrigger className="group flex w-full items-start gap-1.5 rounded-md px-1 py-1 text-left hover:bg-sidebar-accent">
                <ChevronRight className="mt-0.5 size-4 shrink-0 text-muted-foreground transition-transform group-data-[panel-open]:rotate-90" />
                <ProgressLine label={t.title} {...count(allExercises(t))}
                  className="min-w-0 flex-1 [&>div:first-child]:text-sm [&_span:first-child]:font-semibold [&_span:first-child]:text-foreground" />
              </CollapsibleTrigger>
              <CollapsibleContent className="space-y-2 pt-2">
              {byGroup(t.modules).map(({ group, modules }) => {
                if (!group) return modules.map(module)
                const key = `${t.id}/${group}`
                return (
                  <Collapsible key={key} open={!shut.has(key)} onOpenChange={(o) => toggleTrack(key, o)}>
                    <CollapsibleTrigger className="group/g flex w-full items-start gap-1.5 rounded-md px-1.5 py-1 text-left hover:bg-sidebar-accent">
                      <ChevronRight className="mt-0.5 size-3.5 shrink-0 text-muted-foreground transition-transform group-data-[panel-open]/g:rotate-90" />
                      <ProgressLine label={group} {...count(modules.flatMap((m) => m.exercises))}
                        className="min-w-0 flex-1 [&>div:first-child]:text-[13px] [&_span:first-child]:font-medium [&_span:first-child]:text-foreground" />
                    </CollapsibleTrigger>
                    <CollapsibleContent className="ml-3 space-y-2 border-l pt-2 pl-1">{modules.map(module)}</CollapsibleContent>
                  </Collapsible>
                )
              })}
              </CollapsibleContent>
            </Collapsible>
          ))}
        </nav>
      </ScrollArea>
    </aside>
  )

  function module(m: Module) {
    const c = count(m.exercises)
    const k = moduleKey(m)
    return (
      <Collapsible key={k} open={open.has(k)} onOpenChange={(o) => toggle(k, o)}>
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
  }
}
