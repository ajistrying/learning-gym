# Multi-agent topology: one task, three shapes

**Why this exists.** "Should this be multi-agent?" is one of the first questions in an agent design
interview, and "yes, because it's more modular" is the wrong answer. Several agents means more LLM
calls, more latency, and new ways to fail: lost context, agents waiting on each other, loops. It pays
off only for specific reasons. The fastest way to see the trade-off is to build the same task three
ways and measure.

**The task.** "A weekend in Lisbon: what's the weather and the flight price?" Two tools,
`get_weather` and `get_flight_price`, and one interface for every topology:

```python
run(topology, model, question) -> Result(answer, llm_calls, hops)
```

## The three shapes

```
1. single agent           2. supervisor + specialists            3. peer handoffs
                                                                   
   [assistant]               [supervisor] <------+                  [weather] --transfer_to_flights--> [flights]
   tools: both                |  routes (LLM)     | final line only     ^                                   |
                              +--> [weather] -----+                    +------transfer_to_weather----------+
                              +--> [flights] -----+                  shared conversation, no boss
```

| | single | supervisor | handoffs |
|---|---|---|---|
| Who decides what runs next | the one agent | a router LLM (or code) | the agent in control, via a handoff tool |
| What each agent sees | everything | only its task (private scratchpad) | the whole shared conversation |
| What flows back | n/a | a summary (its final line) | everything it did |
| LLM calls here | 2 | 7 | 4 |
| Typical fit | most tasks, while the tool list stays manageable | decomposable work, parallel subtasks, a single owner of the answer | conversations that move between domains (triage -> billing) |

**Shared vs private state is the real design decision.** In the supervisor version, the flights
specialist never sees the weather agent's tool calls, and the supervisor sees only each
specialist's final line. That is *context isolation*: each context window stays small and on-topic,
which is the main reason multi-agent systems win on broad research tasks. The price is *lost
context*: if the flights agent needed something the weather agent found, the summary had better
contain it. Handoffs are the opposite: one shared transcript, nothing lost, but every agent pays to
read everything and can be confused by the others' tool chatter.

## When splitting pays off

| Reason to split | Why it helps | Cheaper alternative to try first |
|---|---|---|
| Context isolation: subtasks generate lots of tokens the others don't need | each window stays small; the lead sees summaries | trim tool output, summarize in place (24) |
| Parallelism: independent subtasks (research 5 companies) | wall-clock time drops; Send fan-out | parallel tool calls in one agent, map-reduce (13) |
| Different tools/permissions: the refund agent may move money, the FAQ agent may not | least privilege per agent; smaller tool lists | a deterministic gate on the risky tool (28) |
| Different models/prompts: a cheap model for triage, a strong one for the hard part | cost and quality tuned per role | a routed workflow with two prompts (23) |
| Separate teams own separate parts | independent deploys and evals | a shared tool library |

| Reason NOT to split | What goes wrong |
|---|---|
| The task is sequential and tightly coupled (most coding) | agents re-discover each other's context; handoff summaries drop details |
| Latency matters | each routing decision is a full LLM round trip (here: 3 of 7 calls do no work) |
| You can't yet evaluate the single agent | you can't tell if the split helped (29) |
| "It's more modular" | modularity is a code property; you get it with functions and subgraphs, no extra LLM |

Anthropic's research system is the canonical "it paid off" case: a lead agent with parallel
subagents beat a single agent by a wide margin on breadth-first research, *and* used roughly 15x
the tokens of a chat. Both halves of that sentence matter.

## Mechanics you'll need
- `make_agent(model, name, prompt, tools)` (given) is a ReAct loop compiled as a **subgraph**.
- **A subgraph used directly as a node shares state keys with the parent.** When it finishes it returns
  its *whole* state, so any key with a reducer gets merged again. That's why `make_agent` uses plain
  `MessagesState` (messages merge by id, so no duplicates) while the parent `State` adds
  `hops: Annotated[list, operator.add]`.
- **A wrapper node** (supervisor version) calls `agent.invoke(...)` itself, so you choose exactly
  what goes in and what comes out: that's how you get private state.
- **A handoff is a tool that returns a `Command`**: `Command(goto="flights", graph=Command.PARENT,
  update=...)`. `ToolNode` passes it up; `graph=Command.PARENT` means "route in the graph that contains
  me". `InjectedState` and `InjectedToolCallId` give the tool the agent's messages and its own call id
  without showing them to the LLM. Two traps: (1) the AIMessage that called the tool lives only in the
  subgraph until you put it in the update, and (2) every tool call needs a `ToolMessage` answer or
  the next model call gets an invalid history.
- **Count, don't guess.** `CountLLMCalls` (given) is a callback handler; pass it as
  `config={"callbacks": [counter]}` and it sees every chat-model call, inside subgraphs too. That's
  the same mechanism tracing tools use (30).

## Your task (`exercise.py`)
1. `build_single(model)`: one node, `assistant`, running `make_agent` with both tools; `hops=["assistant"]`.
2. `make_specialist_node(model, name)` and `build_supervisor(model, max_turns=4)`: wrapper nodes with
   private scratchpads; the supervisor routes with `with_structured_output(Route)`, records
   `hops=["supervisor"]` per decision, answers with `Route.answer` on FINISH, and ends with a fallback
   message after `max_turns` decisions.
3. `make_handoff_tool(target)` and `build_handoffs(model, entry="weather")`: two peers, no supervisor.
4. `run(topology, model, question) -> Result`: `ValueError` for an unknown topology.

The tests check that every topology answers, measure calls and hops, and check what each agent could see.

## What an interviewer would probe
- **"Why multiple agents?"** Name a concrete reason from the table (isolation, parallelism,
  permissions, model mix) and what you measured. Then name the cost.
- **"What does each agent see?"** Draw the state boundary. Who owns the conversation history? What
  crosses back: full transcript, summary, or structured result?
- **"What if the supervisor and a specialist disagree / loop?"** A turn budget, a fallback answer,
  and a trace (`hops`) that shows the loop.
- **"How does a handoff keep history valid?"** The ToolMessage for the transfer call, and passing the
  caller's messages along.
- **"Handoffs or supervisor for customer support?"** Handoffs when the user talks to whoever holds
  control (support -> billing -> back); supervisor when one agent must own the plan and the final
  answer. Exercise 32 makes you decide.
- **"How would you know the split helped?"** Same eval set (29), compare task success, calls, tokens
  and p95 latency (30) per topology. This exercise's `Result` is the minimal version of that table.
- **Failure modes to name:** context lost in summaries, duplicated work, two agents both acting on
  a side effect, infinite ping-pong handoffs, a router that picks an agent that doesn't exist (use a
  `Literal`, stage 15).

## How this connects
- **14 subgraphs / 17 private schemas**: the state-boundary mechanics behind "shared vs private".
- **15 supervisor**: the router; here it gets a finish answer and competes with two alternatives.
- **20 Command routing**: `Command.PARENT` is the same `goto` one level up.
- **23 workflow vs agent**: the first question is whether you need an agent at all, before how many.
- **24 context engineering, 30 observability/cost**: the two lenses to judge a topology with.
