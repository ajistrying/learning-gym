# Durable execution: idempotent side effects and crash recovery

**Why this exists.** An agent that pauses for a human, or runs for an hour, *will* be restarted
at some point: deploys, OOM kills, a laptop lid closing. **Durable execution** means the run picks
up where it left off instead of starting over. LangGraph gets this from checkpoints (stage 10).
The catch is that it resumes at the granularity of a **node**, and the outside world doesn't roll
back with it.

**First principles**
- Checkpoints are written **between** super-steps, never in the middle of a node. A node either
  completed (its writes are saved) or it didn't (its writes are thrown away and it runs again).
- So a node re-runs **from its first line** whenever it didn't complete: after `interrupt()` +
  resume (stage 11), after a retry (stage 21), after a crash + `invoke(None, config)`.
  Execution is *at-least-once*.
- Anything a node does to the outside world before it completes (email, payment, API write) can
  therefore happen twice. Three tools, best first:
  1. **Split the side effect into its own node.** Once that node completes, its checkpoint
     records it as done, and later re-runs of *other* nodes don't repeat it.
  2. **Idempotency key.** Give the external call a key the provider dedupes on
     (Stripe, most payment and queue APIs). The key must be **derived from durable state**
     (`f"order:{order_id}"`). A `uuid4()` made inside the node is different on every re-run, which
     makes it useless.
  3. **Check-then-act on state** (`if state.get("charge_id"): skip`). It only works when the
     "done" marker was written by an *earlier, completed* node. A node can't check its own
     not-yet-committed writes, so `if not state.get("notified"): notify()` before an `interrupt()`
     in the same node still sends twice.
- **Resume after a crash**: build the graph again with the same checkpointer and call
  `graph.invoke(None, {"configurable": {"thread_id": ...}})`. `None` means "no new input, continue".
  `get_state(config).next` shows which node will run.

**Durability modes** (`invoke/stream(..., durability=...)`) decide *when* checkpoints hit storage:

| mode | writes | if the process is killed mid-run |
|---|---|---|
| `"exit"` | once, when the run returns, errors or interrupts | everything since the run started is lost |
| `"async"` (default) | in the background while the next step runs | the last step or so may be lost |
| `"sync"` | before the next step starts | nothing completed is lost; slowest |

A Python exception is a *graceful* exit, so even `"exit"` saves on it. The difference shows up
on a hard kill. That's what the last test checks: at the moment the charge request goes out,
does storage already know the order was approved?

## Your task (`exercise.py`)
`exercise.py` holds a working first draft with one node that notifies, interrupts and charges.
`services.py` has the fake notifier and payment provider (read it). Rewrite `build_graph` so that:

1. `notify_approver` sends `("approver", f"Approve order {order_id} for ${amount}?")` and returns
   `{"notified": True}`. It's its own node, so it sends **once** across pause and resume.
2. `request_approval` calls `interrupt({"order_id": ..., "amount": ...})` and returns
   `Command(update={"approved": bool(decision)}, goto="charge" if decision else END)`.
3. `charge` calls `payments.charge(amount, idempotency_key=f"order:{order_id}")` and returns
   `{"charge_id": ...}`.
4. `START -> notify_approver -> request_approval`, `charge -> END`, compiled with the checkpointer.

Then fix `DURABILITY`: money moves in this graph. `start` / `decide` / `recover` are given.

## How this connects
This is stage **11**'s re-execution rule ("code before `interrupt()` runs twice"), made concrete,
plus stage **10**'s checkpoints used for recovery instead of memory. Retries (**21**) re-run nodes
the same way, so the same idempotency rules apply. Routing out of the approval node is a
`Command` from **20**. In the python track this is the unit-of-work / outbox idea
(**python/32-domain-events-uow**): decide what is committed before you touch the outside world.
