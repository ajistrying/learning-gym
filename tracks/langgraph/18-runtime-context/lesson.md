# Runtime context and dependency injection

**Why this exists.** Nodes need things that aren't *about* the task: the chat model, the current
user's id, a database client, a word limit. Where do they live? Not in state: state is the data the
graph reasons about, it's checkpointed after every step, shown in streams and replayed in time
travel. A model object there is unserializable, a user id there can be overwritten by any node,
and a setting there gets frozen into old checkpoints. LangGraph has a separate channel for per-run
dependencies: the **runtime context**.

**First principles**
- Declare the shape: `StateGraph(State, context_schema=Context)`, where `Context` is a dataclass
  (or TypedDict / Pydantic model).
- Pass it per call: `graph.invoke(inputs, config, context=Context(...))`. Same for `stream`.
- Receive it in a node by adding a second parameter typed `Runtime[Context]`:
  `def node(state, runtime: Runtime[Context])` and read `runtime.context.model`. LangGraph injects
  by parameter **name**: it inspects the signature for `runtime`, `config` (typed `RunnableConfig`),
  `writer`, `store`. Call it `rt` and you get a `TypeError` for a missing argument.
- Context is **read-only for the run and never checkpointed**. Resuming a thread later takes a new
  context, which is how you'd swap the model or rotate a credential mid-conversation.

Three ways to hand a node a dependency:

| | closure (`build_graph(model)`, stage 05) | `config["configurable"]` | `context=` + `Runtime` |
|---|---|---|---|
| fixed when | graph is compiled | each call | each call |
| typed | yes | no (a dict of strings) | yes (`context_schema`) |
| good for | app-wide singletons | `thread_id`, checkpoint ids (LangGraph's own keys) | per-user / per-request deps |

So: compile once at start-up, then serve many users and models by changing only the `context`.

**Gotchas.** Forget `context=` and `runtime.context` is just `None`, with no error until you touch
it. A plain dict passed as `context=` is coerced into your dataclass.

## Your task (`exercise.py`)
`Context(user_id, model, max_words=20)`, `State` and `system_prompt(ctx)` are given. The tests use
the scripted fake model from stage 05 (`fakes.py`).

1. `respond(state, runtime: Runtime[Context])`: call
   `runtime.context.model.invoke([SystemMessage(system_prompt(ctx)), HumanMessage(state["question"])])`
   and return `{"answer": ...}`: the reply's `.text` cut to the first `max_words` words (split on
   whitespace, joined with single spaces).
2. `build_graph(checkpointer=None)`: `StateGraph(State, context_schema=Context)`, one node `"respond"`,
   `START -> respond -> END`, compiled with the checkpointer.
3. `ask(graph, question, context, thread_id=None) -> str`: invoke with `{"question": question}`, pass
   `context=context`, and a `{"configurable": {"thread_id": ...}}` config only when `thread_id` is
   given. Return the answer.

## How this connects
This is **python/12-dependency-injection** applied to a graph: the node depends on an interface
("something with `.invoke`"), and the caller decides the implementation. Stage **05** did it with a
closure, fine for one model per app. Context is the per-request version. Stage **10** showed what
the checkpointer saves; this stage is about what it should *not* save. **21** reads
`runtime.execution_info` for retry state, and **19** gets the stream writer from the same `Runtime`.
