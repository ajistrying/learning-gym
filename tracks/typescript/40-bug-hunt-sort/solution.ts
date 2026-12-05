// Tournament stats: a leaderboard and a few summary numbers for the results page.

export type Player = { name: string; score: number }

export type Standing = { rank: number; name: string; score: number }

/**
 * Highest score first; equal scores share a rank ("1, 2, 2, 4") and are listed by name.
 * Must not reorder the caller's array: the roster page shows players in sign-up order.
 */
export function leaderboard(players: Player[]): Standing[] {
  const ordered = [...players].sort((a, b) => b.score - a.score || a.name.localeCompare(b.name))
  const standings: Standing[] = []
  ordered.forEach((p, i) => {
    const prev = standings[i - 1]
    const rank = prev && prev.score === p.score ? prev.rank : i + 1
    standings.push({ rank, name: p.name, score: p.score })
  })
  return standings
}

/** The `n` highest scores, highest first. */
export function topScores(players: Player[], n: number): number[] {
  return players
    .map((p) => p.score)
    .sort((a, b) => b - a)
    .slice(0, n)
}

/** Median score; undefined for an empty list. */
export function medianScore(players: Player[]): number | undefined {
  const scores = players.map((p) => p.score).sort((a, b) => a - b)
  if (scores.length === 0) return undefined
  const mid = Math.floor(scores.length / 2)
  const hi = scores[mid]
  const lo = scores[scores.length % 2 === 0 ? mid - 1 : mid]
  return hi === undefined || lo === undefined ? undefined : (lo + hi) / 2
}

/** Player names A-Z, case-insensitive, for the roster dropdown. */
export function namesAlphabetical(players: Player[]): string[] {
  return players.map((p) => p.name).sort((a, b) => a.localeCompare(b, "en", { sensitivity: "base" }))
}
