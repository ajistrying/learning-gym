import { Progress } from "@/components/ui/progress"
import { pct } from "@/lib/api"
import { cn } from "@/lib/utils"

/** A labelled progress bar: "label ........ 3/8". */
export function ProgressLine({ label, done, total, className }: { label?: string; done: number; total: number; className?: string }) {
  return (
    <div className={cn("space-y-1.5", className)}>
      <div className="flex items-baseline justify-between gap-2 text-xs text-muted-foreground">
        {label && <span className="truncate">{label}</span>}
        <span className="ml-auto tabular-nums">
          {done}/{total}
        </span>
      </div>
      <Progress value={pct(done, total)} aria-label={label ?? "progress"} />
    </div>
  )
}
