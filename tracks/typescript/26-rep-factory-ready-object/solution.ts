export type Doc = { id: string; text: string }

export type SearchIndex = {
  readonly size: number
  search(query: string): string[]
}

const words = (text: string) => text.toLowerCase().match(/[a-z0-9]+/g) ?? []

export function createSearchIndex(docs: readonly Doc[]): SearchIndex {
  const postings = new Map<string, Set<string>>()
  for (const doc of docs) {
    for (const word of words(doc.text)) {
      const ids = postings.get(word) ?? new Set<string>()
      ids.add(doc.id)
      postings.set(word, ids)
    }
  }
  return {
    size: docs.length,
    search(query) {
      const [first, ...rest] = words(query)
      if (first === undefined) return []
      return [...(postings.get(first) ?? [])].filter((id) => rest.every((w) => postings.get(w)?.has(id))).sort()
    },
  }
}
