/** Delivers a formatted message to an address; throws on failure. */
export type Transport = (address: string, body: string) => void

export interface Notifier {
  send(to: string, message: string): void
}

const channel = (transport: Transport, format: (message: string) => string): Notifier => ({
  send: (to, message) => transport(to, format(message)),
})

export const email = (transport: Transport) => channel(transport, (m) => `Subject: [alert]\n\n${m}`)
export const slack = (transport: Transport) => channel(transport, (m) => `:rotating_light: ${m}`)
export const sms = (transport: Transport) => channel(transport, (m) => m.slice(0, 160))

export function withRetry(inner: Notifier, attempts: number): Notifier {
  return {
    send(to, message) {
      for (let attempt = 1; ; attempt++) {
        try {
          return inner.send(to, message)
        } catch (err) {
          if (attempt >= attempts) throw err
        }
      }
    },
  }
}

export function withLogging(inner: Notifier, log: string[]): Notifier {
  return {
    send(to, message) {
      inner.send(to, message)
      log.push(`sent to ${to}`)
    },
  }
}
