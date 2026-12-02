# Checkpointing, memory and time travel

**Why this exists.** Without persistence a graph forgets everything when `invoke` returns, so a chat
needs the caller to resend the whole history every time. A **checkpointer** saves the state after
every super-step. That one mechanism gives you multi-turn memory, crash recovery, inspection of every
intermediate state, human-in-the-loop pauses (next stage) and **time travel**.

**First principles**
- `builder.compile(checkpointer=InMemorySaver())` (use Postgres/SQLite savers in production).
- Every call names a **thread**: `config = {"configurable": {"thread_id": "user-42"}}`. Each thread
  is an independent conversation. Same thread -> state is loaded, your input is applied through the
  reducers, the run continues.
- `graph.get_state(config)` -> `StateSnapshot` with `.values` (the state), `.next` (nodes still to
  run; `()` when finished), `.config` (points at that exact checkpoint) and `.metadata`.
- `graph.get_state_history(config)` yields every snapshot, **newest first**.
- **Time travel**: invoking with a snapshot's `.config` (which contains a `checkpoint_id`) resumes
  *from that point*. New input forks a new branch; the old branch is kept.

```
thread "t":  (0 msgs) -> [user a, ai A] -> [user a, ai A, user b, ai B]
                               \
                                +-> fork: [user a, ai A, user c, ai C]   <- new latest state
```

## Your task (`exercise.py`)
1. `build_chatbot(model, checkpointer)`: the chatbot from stage 05 (node given) compiled **with** the
   checkpointer.
2. `chat(graph, thread_id, text) -> str`: send only the new user message on that thread; return the
   reply text.
3. `transcript(graph, thread_id) -> list[str]`: the text of every message in the thread's current state
   (`[]` for an unknown thread).
4. `fork(graph, thread_id, n_messages, text) -> str`: find the **finished** snapshot (`next == ()`)
   in the thread's history whose state has exactly `n_messages` messages, invoke from its config with
   the new user message, and return the reply text. Raise `ValueError` if no such snapshot exists.
