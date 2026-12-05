// TODO(refactor): alerting for an ops dashboard. Each combination of channel + behaviour is its own
// subclass, the retry loop is copy-pasted, and adding SMS would mean three more classes.
// Replace the tree with one small interface plus composable wrappers (see lesson.md).

/** Delivers a formatted message to an address; throws on failure. */
export type Transport = (address: string, body: string) => void

export class Notifier {
  protected transport: Transport
  constructor(transport: Transport) {
    this.transport = transport
  }
  protected format(message: string): string {
    return message
  }
  send(to: string, message: string): void {
    this.transport(to, this.format(message))
  }
}

export class EmailNotifier extends Notifier {
  protected override format(message: string): string {
    return `Subject: [alert]\n\n${message}`
  }
}

export class SlackNotifier extends Notifier {
  protected override format(message: string): string {
    return `:rotating_light: ${message}`
  }
}

export class RetryingEmailNotifier extends EmailNotifier {
  override send(to: string, message: string): void {
    for (let attempt = 1; ; attempt++) {
      try {
        return super.send(to, message)
      } catch (err) {
        if (attempt >= 3) throw err
      }
    }
  }
}

export class RetryingSlackNotifier extends SlackNotifier {
  override send(to: string, message: string): void {
    for (let attempt = 1; ; attempt++) {
      try {
        return super.send(to, message)
      } catch (err) {
        if (attempt >= 3) throw err
      }
    }
  }
}

export class LoggingRetryingSlackNotifier extends RetryingSlackNotifier {
  log: string[] = []
  override send(to: string, message: string): void {
    super.send(to, message)
    this.log.push(`sent to ${to}`)
  }
}
