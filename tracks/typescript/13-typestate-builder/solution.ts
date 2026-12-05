export type Method = "GET" | "POST" | "PUT" | "DELETE"
export type HttpRequest = { url: string; method: Method; headers: Record<string, string>; body?: string }

type State = { url?: string; method?: Method; headers: Record<string, string>; body?: string }

export class RequestBuilder<Missing extends "url" | "method"> {
  // Type-only: makes Missing part of the class's shape so RequestBuilder<"url"> != RequestBuilder<never>.
  declare private readonly missing: Missing
  readonly #state: State

  constructor(state: State = { headers: {} }) {
    this.#state = state
  }

  url(u: string): RequestBuilder<Exclude<Missing, "url">> {
    return new RequestBuilder({ ...this.#state, url: u })
  }

  method(m: Method): RequestBuilder<Exclude<Missing, "method">> {
    return new RequestBuilder({ ...this.#state, method: m })
  }

  header(name: string, value: string): RequestBuilder<Missing> {
    return new RequestBuilder({ ...this.#state, headers: { ...this.#state.headers, [name]: value } })
  }

  body(text: string): RequestBuilder<Missing> {
    return new RequestBuilder({ ...this.#state, body: text })
  }

  build(this: RequestBuilder<never>): HttpRequest {
    const { url, method, headers, body } = this.#state
    // The types guarantee these are set; the check satisfies the compiler without a cast.
    if (url === undefined || method === undefined) throw new Error("unreachable: url and method are required")
    return body === undefined ? { url, method, headers: { ...headers } } : { url, method, headers: { ...headers }, body }
  }
}

export function request(): RequestBuilder<"url" | "method"> {
  return new RequestBuilder()
}
