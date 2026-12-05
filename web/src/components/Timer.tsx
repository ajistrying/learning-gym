import { Timer as TimerIcon, TimerReset } from "lucide-react"
import { useCallback, useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import { cn } from "@/lib/utils"

type Saved = { start: number; stopped?: number }
const fmt = (ms: number) => {
  const s = Math.floor(ms / 1000)
  return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`
}

/** Interview-style stopwatch per exercise. Survives reloads; stops when the tests pass. */
export function useTimer(id: string) {
  const key = `timer:${id}`
  const read = useCallback((): Saved | null => JSON.parse(localStorage.getItem(key) ?? "null"), [key])
  const [saved, setSaved] = useState<Saved | null>(read)
  const [now, setNow] = useState(Date.now())
  useEffect(() => setSaved(read()), [read])
  useEffect(() => {
    if (!saved || saved.stopped) return
    const t = setInterval(() => setNow(Date.now()), 1000)
    return () => clearInterval(t)
  }, [saved])
  const write = (s: Saved | null) => (setSaved(s), s ? localStorage.setItem(key, JSON.stringify(s)) : localStorage.removeItem(key))
  return {
    running: !!saved && !saved.stopped,
    elapsed: saved ? (saved.stopped ?? now) - saved.start : 0,
    started: !!saved,
    start: () => write({ start: Date.now() }),
    stop: () => saved && !saved.stopped && write({ ...saved, stopped: Date.now() }),
    reset: () => write(null),
    fmt,
  }
}

export function TimerButton({ timer, minutes }: { timer: ReturnType<typeof useTimer>; minutes?: number }) {
  const over = !!minutes && timer.elapsed > minutes * 60_000
  if (!timer.started)
    return (
      <Button variant="ghost" size="sm" onClick={timer.start} title={minutes ? `Start the clock (target ${minutes} min)` : "Start the clock"}>
        <TimerIcon /> <span className="hidden xl:inline">{minutes ? `${minutes} min` : "Timer"}</span>
      </Button>
    )
  return (
    <span className={cn("flex items-center gap-1 rounded-md border px-2 py-1 font-mono text-xs tabular-nums",
      over ? "border-amber-500/50 text-amber-600" : timer.running ? "text-foreground" : "text-emerald-600")}
      title={minutes ? `Target ${minutes} min` : undefined}>
      <TimerIcon className="size-3.5" />
      {timer.fmt(timer.elapsed)}{minutes ? <span className="text-muted-foreground"> / {minutes}:00</span> : null}
      <button onClick={timer.reset} className="ml-1 text-muted-foreground hover:text-foreground" title="Reset the clock" aria-label="Reset the clock">
        <TimerReset className="size-3.5" />
      </button>
    </span>
  )
}
