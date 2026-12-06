// Read-only: the shape of a review comment. Point `line` at a line of pr.ts.

// blocker: must fix before merge (data loss, security hole, crash, wrong results for users)
// major:   should fix before merge (real bug in an edge case, perf cliff, maintainability trap)
// minor:   worth fixing, can be a follow-up (clarity, small risk, missing test for a corner)
// nit:     taste or polish; the author may ignore it
export type Severity = "blocker" | "major" | "minor" | "nit"

export type Comment = { line: number; severity: Severity; note: string }
