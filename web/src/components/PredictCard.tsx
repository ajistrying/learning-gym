import { Lightbulb } from "lucide-react"
import { useEffect, useState } from "react"
import { Button } from "@/components/ui/button"
import type { Predict } from "@/lib/api"
import { cn } from "@/lib/utils"

/** "Predict first" (Brilliant-style): commit to an answer before you code. Remembered per exercise. */
export function PredictCard({ id, p }: { id: string; p: Predict }) {
  const key = `predict:${id}`
  const [picked, setPicked] = useState<number | null>(null)
  useEffect(() => {
    const saved = localStorage.getItem(key)
    setPicked(saved === null ? null : Number(saved))
  }, [key])
  const choose = (i: number) => (setPicked(i), localStorage.setItem(key, String(i)))
  const answered = picked !== null

  return (
    <div className="rounded-lg border bg-card p-4">
      <div className="mb-3 flex items-center gap-2 text-sm font-medium">
        <Lightbulb className="size-4 text-amber-500" /> Predict first
      </div>
      <p className="mb-3 text-sm">{p.question}</p>
      <div className="space-y-1.5">
        {p.choices.map((c, i) => (
          <button
            key={i}
            disabled={answered}
            onClick={() => choose(i)}
            className={cn("flex w-full items-start gap-2 rounded-md border px-3 py-2 text-left text-sm transition-colors",
              !answered && "hover:bg-muted",
              answered && i === p.answer && "border-emerald-500 bg-emerald-500/10",
              answered && i === picked && i !== p.answer && "border-rose-500 bg-rose-500/10")}
          >
            <span className="font-mono text-xs text-muted-foreground">{String.fromCharCode(97 + i)}</span>
            <span>{c}</span>
          </button>
        ))}
      </div>
      {answered && (
        <div className="mt-3 flex items-start justify-between gap-3 text-sm">
          <p className="text-muted-foreground">
            <span className={cn("font-medium", picked === p.answer ? "text-emerald-600" : "text-rose-600")}>
              {picked === p.answer ? "Correct. " : "Not quite. "}
            </span>
            {p.why}
          </p>
          <Button variant="ghost" size="sm" onClick={() => (setPicked(null), localStorage.removeItem(key))}>
            Retry
          </Button>
        </div>
      )}
    </div>
  )
}
