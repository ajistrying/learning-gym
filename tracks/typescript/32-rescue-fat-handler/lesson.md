# Legacy rescue: the fat request handler

`createBooking` in `exercise.ts` is the most common shape of legacy web code: one function that
authenticates, validates, applies business rules, writes to storage, and formats the response. Each
concern is fine on its own; together they mean:

- the business rules ("guests get 60 minutes", "no overlaps") can only be tested by building fake
  HTTP requests and a seeded database;
- `body: any` lets a typo like `body.romId` compile;
- the next endpoint (`cancelBooking`, currently a 501) will copy the auth block and the row mapping.

**The layers**, each with one reason to change:

| layer | knows about | doesn't know about |
|---|---|---|
| **handler** | headers, params, status codes, JSON shape | rules, rows |
| **parse** (`parseCreateBooking`) | `unknown` in, `Result<CreateBookingInput, string>` out | HTTP, storage |
| **service** (`BookingService`) | domain types, rules, `BookingError` union | HTTP, rows |
| **repository** (`BookingRepository`) | how domain objects map to rows | rules, HTTP |

**Parse, don't validate.** The legacy code checks fields and then keeps using the untyped `body`.
A parser returns a *new, typed value* (`start: Date`, trimmed `title`), so code after it can't
reach the raw input.

**Errors as values, mapped once.** The service returns `{ kind: "conflict", bookingId }`, not 409:
status codes are an HTTP concern. The handler maps each `kind` to a status and message in one table,
which TypeScript checks for exhaustiveness (`Record<BookingError["kind"], number>`).

**Workflow.** Characterization tests for `POST /bookings` already pass. Extract `parseCreateBooking`
first (pure, easy), then the repository adapter over `Db`, then the service, then shrink the handler
to: authenticate, parse, call service, format. Run the tests after every step. Then add the new
endpoint: it reuses `authenticate`, the repository and the error mapping, and is a few lines.

## Your task

`http.ts` and `db.ts` are read-only. The bottom of `exercise.ts` declares the types. Implement:

- `parseCreateBooking(body)`: same checks, same messages and order as the legacy handler.
- `BookingService` (`constructor(repo: BookingRepository)`):
  - `create(user, input)`: `room-not-found`; `too-long` with `limitMinutes` (60 for guests, else 240);
    `conflict` with the overlapping booking's id (touching end/start is fine); otherwise `repo.add`.
  - `cancel(user, bookingId)`: `booking-not-found`; `forbidden` unless the user owns it or is an admin;
    otherwise `repo.remove` and return the booking.
- A repository class over `Db` (rows use `room_id`, `starts_at` ISO strings, ids from `db.nextBookingId++`).
- `createBookingRoutes(db)` returning thin `createBooking` (unchanged behaviour) and the new
  `cancelBooking` for `DELETE /bookings/:id`: 204 + `end()`; 401 as for create; 400
  `invalid booking id` unless `params.id` is a positive integer; 404 `booking not found`; 403 `not your booking`.

## How this connects

- **TS 06 (parse, don't validate)** and **TS 07 (Result)**: the boundary parser and errors as values.
- **TS 17-20 (inventory)**: the same layers built from scratch; here you carve them out of existing code.
- **python/18-repository** and **python/36-order-service**: repository and service layer in Python.
- **python/27-kata-long-method**: Extract Function at a smaller scale.
