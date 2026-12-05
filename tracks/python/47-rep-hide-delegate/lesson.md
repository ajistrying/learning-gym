# Refactoring rep: message chains → hide delegate

**The smell.** `shipment.order.customer.address.country`. Every function that needs to know where
a parcel goes navigates the whole object graph: shipment → order → customer → address. Each
caller hard-codes the *path*, not just the *answer* it wants.

**Why it hurts.** The path is a structural decision ("the destination is the paying customer's
address") copied into every caller. When the structure changes (gift orders: the parcel goes to
someone else), every chain is now wrong, and nothing flags them. Callers are coupled to three
classes they only pass through.

**The move: hide delegate**
1. Pick the question callers keep asking ("where does this go?", "who receives it?") and name it
   as a method on the object they already hold: `shipment.destination()`.
2. Implement it by delegating one step: `Shipment.destination()` asks its order;
   `Order.destination()` knows about customers. Each class only talks to its direct
   neighbour (the Law of Demeter).
3. Replace the chains in each caller with the new method, running the tests each time.
4. Now the rule "destination is the customer's address" lives in **one** method, so the gift-order
   change happens there and every caller follows.

Don't overdo it: hiding *every* field behind a method turns the class into a pile of
pass-throughs ("middle man" smell). Hide the questions callers actually ask.

## Your task (`exercise.py`)
`shipping_zone`, `label` and `customs_declaration` return exactly what they return today, and:

1. `Order.destination() -> Address` and `Order.recipient_name() -> str`.
2. `Shipment.destination()` and `Shipment.recipient_name()` delegate to the order.
3. Nowhere in the module is there an attribute chain longer than **2 hops**. Hops are counted
   through calls: `shipment.destination().country` is 2 (fine), `self.order.customer.name` is 3
   (not fine). Checked with `ast` over the whole file, methods included.
4. **New requirement:** `Order` gets a field `gift_recipient: Customer | None = None`. When it is
   set, zone, label and customs use the gift recipient's name and address; `order.customer`
   (who paid) is unchanged.

## How this connects
- **17-kata-feature-envy**: the same Law of Demeter, approached from "move behaviour to the
  data". This rep is the other half: give callers a question to ask instead of a path to walk.
- **41-rep-data-clumps**: `Address` is the clump made into a type; here it gets a single way in.
- **42-rep-shotgun-surgery**: message chains are a classic cause of shotgun surgery.
