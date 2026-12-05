// TODO(refactor): every caller of scheduleJob looks like
//   scheduleJob("nightly-report", "0 2 * * *", undefined, 60_000, undefined, true)
// and nobody can tell which `undefined` is which. Replace the positional tail with an options
// object that has defaults (see lesson.md).

export type JobPriority = "low" | "normal" | "high"

export type Job = {
  name: string
  cron: string
  retries: number
  timeoutMs: number
  priority: JobPriority
  notifyOnFailure: boolean
  tags: readonly string[]
}

export function scheduleJob(
  name: string,
  cron: string,
  retries?: number,
  timeoutMs?: number,
  priority?: JobPriority,
  notifyOnFailure?: boolean,
  tags?: readonly string[],
): Job {
  if (name.trim() === "") throw new Error("job name is required")
  return {
    name,
    cron,
    retries: retries ?? 3,
    timeoutMs: timeoutMs ?? 30_000,
    priority: priority ?? "normal",
    notifyOnFailure: notifyOnFailure ?? false,
    tags: tags ?? [],
  }
}
