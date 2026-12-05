// Inventory service, part 4: the edge. Untrusted input in, typed commands dispatched to the service.
import { err, ok, parseQuantity, parseSku } from "./domain.ts"
import type { DomainError, Quantity, Result, Sku } from "./domain.ts"
import type { InventoryRepository, Product } from "./repository.ts"
import type { InventoryService, Notifier, ServiceError } from "./service.ts"

export type Command =
  | { type: "register"; sku: Sku; name: string; reorderLevel: Quantity }
  | { type: "receive"; sku: Sku; qty: Quantity }
  | { type: "ship"; sku: Sku; qty: Quantity; orderId: string }
  | { type: "adjust"; sku: Sku; delta: number; reason: string }
  | { type: "stock"; sku: Sku }

export type CommandError = { kind: "invalid-command"; reason: string } | DomainError
export type Outcome = Result<Product | Quantity, ServiceError>
export type Dispatch = (command: Command) => Promise<Outcome>
export type Middleware = (next: Dispatch) => Dispatch

// ---------- parsing: unknown -> Command ----------

type Fields = Record<string, unknown>
const invalid = (reason: string): Result<never, CommandError> => err({ kind: "invalid-command", reason })
const COMMAND_TYPES = new Set<string>(["register", "receive", "ship", "adjust", "stock"] satisfies Command["type"][])

function text(o: Fields, key: string): Result<string, CommandError> {
  const v = o[key]
  return typeof v === "string" && v.trim() !== "" ? ok(v.trim()) : invalid(`${key} must be a non-empty string`)
}

function quantity(o: Fields, key: string): Result<Quantity, CommandError> {
  const v = o[key]
  return typeof v === "number" ? parseQuantity(v) : invalid(`${key} must be a number`)
}

export function parseCommand(input: unknown): Result<Command, CommandError> {
  if (typeof input !== "object" || input === null || Array.isArray(input)) return invalid("expected an object")
  const o = input as Fields // checked just above: a non-null, non-array object
  if (typeof o.type !== "string" || !COMMAND_TYPES.has(o.type)) return invalid(`unknown command type: ${String(o.type)}`)
  const rawSku = text(o, "sku")
  if (!rawSku.ok) return rawSku
  const sku = parseSku(rawSku.value)
  if (!sku.ok) return sku

  switch (o.type) {
    case "register": {
      const name = text(o, "name")
      if (!name.ok) return name
      const reorderLevel = quantity(o, "reorderLevel")
      if (!reorderLevel.ok) return reorderLevel
      return ok({ type: "register", sku: sku.value, name: name.value, reorderLevel: reorderLevel.value })
    }
    case "receive": {
      const qty = quantity(o, "qty")
      if (!qty.ok) return qty
      return ok({ type: "receive", sku: sku.value, qty: qty.value })
    }
    case "ship": {
      const qty = quantity(o, "qty")
      if (!qty.ok) return qty
      const orderId = text(o, "orderId")
      if (!orderId.ok) return orderId
      return ok({ type: "ship", sku: sku.value, qty: qty.value, orderId: orderId.value })
    }
    case "adjust": {
      const delta = o.delta
      if (typeof delta !== "number" || !Number.isInteger(delta)) return invalid("delta must be a whole number")
      const reason = text(o, "reason")
      if (!reason.ok) return reason
      return ok({ type: "adjust", sku: sku.value, delta, reason: reason.value })
    }
    default:
      return ok({ type: "stock", sku: sku.value })
  }
}

// ---------- dispatching: Command -> service call ----------

export function createDispatcher(service: InventoryService): Dispatch {
  return async (command) => {
    switch (command.type) {
      case "register":
        return service.registerProduct({ sku: command.sku, name: command.name, reorderLevel: command.reorderLevel })
      case "receive":
        return service.receive(command.sku, command.qty)
      case "ship":
        return service.ship(command.sku, command.qty, command.orderId)
      case "adjust":
        return service.adjust(command.sku, command.delta, command.reason)
      case "stock":
        return service.stock(command.sku)
    }
  }
}

/** The first middleware is the outermost: it sees the command first and the outcome last. */
export function compose(dispatch: Dispatch, ...middleware: Middleware[]): Dispatch {
  return middleware.reduceRight((next, mw) => mw(next), dispatch)
}

// ---------- the new requirement, added from the outside ----------

export function lowStockAlerts(repo: InventoryRepository, notifier: Notifier): Middleware {
  return (next) => async (command) => {
    const outcome = await next(command)
    if (outcome.ok && typeof outcome.value === "number" && (command.type === "ship" || command.type === "adjust")) {
      const product = await repo.findProduct(command.sku)
      if (product && outcome.value <= product.reorderLevel) {
        await notifier.notify(`Low stock: ${command.sku} has ${outcome.value} left (reorder level ${product.reorderLevel})`)
      }
    }
    return outcome
  }
}

export async function handle(
  input: unknown,
  dispatch: Dispatch,
): Promise<Result<Product | Quantity, CommandError | ServiceError>> {
  const command = parseCommand(input)
  return command.ok ? dispatch(command.value) : command
}
