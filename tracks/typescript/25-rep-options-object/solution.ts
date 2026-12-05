export type JobPriority = "low" | "normal" | "high"

export type JobOptions = {
  retries?: number
  timeoutMs?: number
  priority?: JobPriority
  notifyOnFailure?: boolean
  tags?: readonly string[]
  maxConcurrent?: number
}

export type Job = { name: string; cron: string } & Required<JobOptions>

export const DEFAULT_JOB_OPTIONS = {
  retries: 3,
  timeoutMs: 30_000,
  priority: "normal",
  notifyOnFailure: false,
  tags: [],
  maxConcurrent: 1,
} as const satisfies Required<JobOptions>

export function scheduleJob(name: string, cron: string, options: JobOptions = {}): Job {
  if (name.trim() === "") throw new Error("job name is required")
  const {
    retries = DEFAULT_JOB_OPTIONS.retries,
    timeoutMs = DEFAULT_JOB_OPTIONS.timeoutMs,
    priority = DEFAULT_JOB_OPTIONS.priority,
    notifyOnFailure = DEFAULT_JOB_OPTIONS.notifyOnFailure,
    tags = DEFAULT_JOB_OPTIONS.tags,
    maxConcurrent = DEFAULT_JOB_OPTIONS.maxConcurrent,
  } = options
  return { name, cron, retries, timeoutMs, priority, notifyOnFailure, tags, maxConcurrent }
}
