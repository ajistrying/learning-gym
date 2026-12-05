export type Method = "GET" | "POST" | "PUT" | "DELETE"
export type HttpRequest = { url: string; method: Method; headers: Record<string, string>; body?: string }

// A classic mutable builder: build() is callable at any time and forgetting .url() is a runtime bug.
// Make it immutable, and make the type track which required parts are still missing.
export class RequestBuilder {
  url(u: string): RequestBuilder {
    throw new Error("not implemented")
  }

  method(m: string): RequestBuilder {
    throw new Error("not implemented")
  }

  header(name: string, value: string): RequestBuilder {
    throw new Error("not implemented")
  }

  body(text: string): RequestBuilder {
    throw new Error("not implemented")
  }

  build(): HttpRequest {
    throw new Error("not implemented")
  }
}

export function request(): RequestBuilder {
  return new RequestBuilder()
}
