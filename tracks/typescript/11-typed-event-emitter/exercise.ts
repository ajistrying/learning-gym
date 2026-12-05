// A stringly-typed emitter: any event name, any payload. Make the compiler check both.
export class Emitter<Events extends object> {
  on(event: string, listener: (payload: unknown) => void): () => void {
    throw new Error("not implemented")
  }

  once(event: string, listener: (payload: unknown) => void): () => void {
    throw new Error("not implemented")
  }

  emit(event: string, payload: unknown): void {
    throw new Error("not implemented")
  }

  listenerCount(event: string): number {
    throw new Error("not implemented")
  }
}
