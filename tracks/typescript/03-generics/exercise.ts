// These signatures throw type information away: everything goes in and comes out as `unknown`.
// Make them generic (see lesson.md) so callers get precise types back.

export function pluck(items: unknown[], key: string): unknown[] {
  throw new Error("not implemented")
}

export function groupBy(items: unknown[], keyOf: (item: unknown) => string): Map<string, unknown[]> {
  throw new Error("not implemented")
}

export class Stack {
  push(item: unknown): void {
    throw new Error("not implemented")
  }

  pop(): unknown {
    throw new Error("not implemented")
  }

  peek(): unknown {
    throw new Error("not implemented")
  }

  get size(): number {
    throw new Error("not implemented")
  }
}
