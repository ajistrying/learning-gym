// Read-only support file: the slice of an Express-style request/response the handlers use.
export type Request = {
  headers: Record<string, string | undefined>
  params: Record<string, string | undefined>
  body: unknown
}

export interface Response {
  status(code: number): Response
  json(body: unknown): void
  end(): void
}
