# Smell kata: feature envy and the Law of Demeter

**Why this exists.** The paperboy reaches into a customer's pocket, takes the wallet, checks the
balance and removes cash. In real life that's theft; in code it's *coupling*. If the customer starts
paying by card, the paperboy breaks, even though nothing about delivering papers changed.

**First principles**
- **Feature envy**: a function that is more interested in another object's data than in its own.
  `invoice_total(order)` loops over `order.lines` and multiplies `line.product.price * line.qty`;
  every piece of knowledge it uses belongs to `Order` and `OrderLine`.
- **Law of Demeter** ("talk to friends, not strangers"): a method should call methods on itself,
  its parameters, and objects it creates, not on objects *returned by* those. `a.b.c.do()` is a
  warning sign.
- **Tell, don't ask**: instead of asking an object for its data and deciding for it, tell it what you
  want (`customer.pay(amount)`) and let it decide how.
- The fix is usually to **move behaviour to where the data lives**. Each object then exposes a
  small, meaningful interface and hides its internals.
- A nice side effect: collaborators can be replaced by anything with that small interface, which
  the tests below exploit.

**Arjan's angle:** he frames this as cohesion. Put behaviour next to the data it needs, and keep the
public surface of each class small.

## Your task (`exercise.py`)
1. `Wallet.withdraw(amount: int) -> None`: raise `InsufficientFunds` if the balance is too low,
   otherwise subtract.
2. `Customer.pay(amount: int) -> int`: delegates to its wallet's `withdraw` and returns `amount`.
   It must only call `withdraw` on the wallet (never read `balance`).
3. `Paperboy.collect(customer, amount)`: calls `customer.pay(amount)` and adds the result to
   `self.collected`. It must not touch `customer.wallet`. Errors propagate.
4. `OrderLine.total() -> int` and `Order.total() -> int` (sum of each line's `total()`; `Order`
   must not reach into `line.product`). Delete `invoice_total`.
