import { CheckCircle2, Circle, CircleDot, RotateCcw } from "lucide-react"
import type { Status } from "@/lib/api"
import { cn } from "@/lib/utils"

export function StatusIcon({ s, className }: { s: Status; className?: string }) {
  const c = cn("size-4 shrink-0", className)
  if (s.review_due) return <RotateCcw className={cn(c, "text-amber-500")} aria-label="review due" />
  if (s.solved) return <CheckCircle2 className={cn(c, "text-emerald-500")} aria-label="solved" />
  if (s.attempts) return <CircleDot className={cn(c, "text-sky-500")} aria-label="in progress" />
  return <Circle className={cn(c, "text-muted-foreground/50")} aria-label="not started" />
}
