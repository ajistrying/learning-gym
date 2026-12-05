// TODO(refactor): the docs-site search index has to be used in exactly this order:
//   const index = new SearchIndex(); index.setDocuments(docs); index.build(); index.search("x")
// Forget build() and search throws at runtime; call setDocuments() again and results go stale.
// Replace it with a factory that returns a ready-to-use index (see lesson.md).

export type Doc = { id: string; text: string }

export class SearchIndex {
  private docs: Doc[] = []
  private postings: Map<string, Set<string>> | null = null

  setDocuments(docs: Doc[]): void {
    this.docs = docs
  }

  build(): void {
    this.postings = new Map()
    for (const doc of this.docs) {
      for (const word of doc.text.toLowerCase().match(/[a-z0-9]+/g) ?? []) {
        const ids = this.postings.get(word) ?? new Set<string>()
        ids.add(doc.id)
        this.postings.set(word, ids)
      }
    }
  }

  search(term: string): string[] {
    if (this.postings === null) throw new Error("index not built: call build() first")
    return [...(this.postings.get(term.toLowerCase()) ?? [])].sort()
  }

  get size(): number {
    return this.docs.length
  }
}
