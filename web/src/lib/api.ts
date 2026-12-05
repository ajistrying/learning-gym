export type Kind = "pytest" | "ts"
export type Status = { solved: boolean; attempts: number; due: string | null; review_due: boolean }
export type ExerciseSummary = Status & { id: string; title: string; kind: Kind }
export type Module = { title: string; project: boolean; exercises: ExerciseSummary[] }
export type Track = { id: string; title: string; blurb: string; modules: Module[] }
export type Predict = { question: string; choices: string[]; answer: number; why?: string }
export type Followup = { question: string; answer: string }
export type Resource = { title: string; url: string; note?: string }
export type FileEntry = { name: string; content: string; editable: boolean }
export type Exercise = Status & {
  id: string; track: string; kind: Kind; title: string; concepts: string[]
  lesson: string; predict?: Predict; followup?: Followup; files: FileEntry[]
  hints: string[]; resources: Resource[]; minutes?: number
}
export type CheckResult = { ok: boolean; output: string; next_review_days: number }

async function call<T>(path: string, init?: RequestInit): Promise<T> {
  const r = await fetch(`/api${path}`, { headers: { "Content-Type": "application/json" }, ...init })
  if (!r.ok) throw new Error((await r.json().catch(() => null))?.detail ?? `${r.status} ${r.statusText}`)
  return r.json()
}

export const api = {
  tracks: () => call<{ tracks: Track[]; current: string | null }>("/tracks"),
  next: (track?: string) => call<{ id: string | null; review: boolean }>(`/next${track ? `?track=${track}` : ""}`),
  exercise: (id: string) => call<Exercise>(`/exercise/${id}`),
  save: (id: string, content: string) => call(`/exercise/${id}/file`, { method: "PUT", body: JSON.stringify({ content }) }),
  check: (id: string) => call<CheckResult>(`/exercise/${id}/check`, { method: "POST" }),
  reset: (id: string) => call(`/exercise/${id}/reset`, { method: "POST" }),
  solution: (id: string) => call<{ name: string; content: string }>(`/exercise/${id}/solution`),
  tutor: (id: string, mode: "hint" | "review") => call<{ text: string }>(`/exercise/${id}/tutor/${mode}`, { method: "POST" }),
}

export const pct = (done: number, total: number) => (total ? Math.round((done / total) * 100) : 0)
export const count = (exs: ExerciseSummary[]) => ({ done: exs.filter((e) => e.solved).length, total: exs.length })
export const allExercises = (t: Track) => t.modules.flatMap((m) => m.exercises)
