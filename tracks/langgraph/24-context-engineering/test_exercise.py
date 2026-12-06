import itertools

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.checkpoint.memory import InMemorySaver

from exercise import SUMMARY_PROMPT, SYSTEM_PROMPT, build_graph, count, split_window, system_message
from fakes import ScriptedChatModel

MAX, KEEP = 300, 150
PINNED = ["Customer name: Ada Lovelace", "Plan: Pro (priority support)"]


def tool_call(order_id, id):
    return AIMessage("", tool_calls=[{"name": "lookup_order", "args": {"order_id": order_id}, "id": id, "type": "tool_call"}])


def make_agent_model():
    ids = itertools.count()

    def respond(msgs):
        last = msgs[-1]
        if isinstance(last, HumanMessage) and "order" in last.content:
            return tool_call(last.content.split()[-1], f"call-{next(ids)}")
        return f"Noted. Anything else I can help with regarding {last.content[:30]}?"

    return ScriptedChatModel(respond=respond)


def make_summarizer():
    n = itertools.count(1)
    return ScriptedChatModel(respond=lambda msgs: f"summary v{next(n)}: customer discussed several orders")


def assert_valid_prompt(msgs):
    assert count(msgs) <= MAX, f"prompt of {count(msgs)} tokens exceeds the {MAX} budget"
    assert isinstance(msgs[0], SystemMessage) and msgs[0].content.startswith(SYSTEM_PROMPT)
    assert not any(isinstance(m, SystemMessage) for m in msgs[1:]), "exactly one system message"
    for fact in PINNED:
        assert fact in msgs[0].content, "pinned facts survive every compaction"
    assert not isinstance(msgs[1], ToolMessage), "window must not start with an orphaned tool result"
    asked = {c["id"] for m in msgs if isinstance(m, AIMessage) for c in m.tool_calls}
    answered = {m.tool_call_id for m in msgs if isinstance(m, ToolMessage)}
    assert asked == answered, "every tool call has its result and every result has its call"


def run_conversation(turns=14):
    model, summarizer = make_agent_model(), make_summarizer()
    graph = build_graph(model, summarizer, max_tokens=MAX, keep_tokens=KEEP, checkpointer=InMemorySaver())
    cfg = {"configurable": {"thread_id": "t"}}
    for i in range(turns):
        text = f"Turn {i}: please check order X{i:03d}" if i % 3 == 0 else f"Turn {i}: I have a question about returns and delivery times"
        first = {"pinned": PINNED, "summary": ""} if i == 0 else {}
        out = graph.invoke({"messages": [HumanMessage(text)], **first}, cfg)
    return model, summarizer, out, text


def test_system_message_layout():
    plain = system_message("", [])
    assert plain.content == SYSTEM_PROMPT
    full = system_message("they want a refund", PINNED).content
    assert full.startswith(SYSTEM_PROMPT) and "they want a refund" in full
    assert all(fact in full for fact in PINNED)


def test_split_window_never_orphans_a_tool_result():
    msgs = [HumanMessage("check order X001 " * 5, id="h1"), tool_call("X001", "c1"),
            ToolMessage("Order X001: shipped " * 4, tool_call_id="c1", id="t1"),
            AIMessage("It shipped.", id="a1"), HumanMessage("thanks", id="h2")]
    budget = count(msgs[2:])  # the boundary lands exactly on the ToolMessage
    dropped, kept = split_window(msgs, budget)
    assert dropped + kept == msgs, "split, never reorder or rewrite"
    assert kept == msgs[3:], "the orphaned ToolMessage moves to the dropped side"
    assert count(kept) <= budget
    dropped, kept = split_window(msgs, 1000)
    assert dropped == [] and kept == msgs


def test_no_compaction_under_budget():
    summarizer = make_summarizer()
    graph = build_graph(make_agent_model(), summarizer, max_tokens=MAX, keep_tokens=KEEP)
    out = graph.invoke({"messages": [HumanMessage("hi")], "pinned": PINNED, "summary": ""})
    assert summarizer.calls == [] and out["summary"] == ""
    assert len(out["messages"]) == 2


def test_budget_and_tool_pairs_hold_on_every_model_call():
    model, summarizer, out, _ = run_conversation()
    assert len(model.calls) > 14, "tool turns cost two model calls"
    for msgs in model.calls:
        assert_valid_prompt(msgs)
    assert len(summarizer.calls) >= 2, "a long conversation needs several compactions"


def test_running_summary_is_updated_not_replaced():
    _, summarizer, out, _ = run_conversation()
    n = len(summarizer.calls)
    assert out["summary"] == f"summary v{n}: customer discussed several orders"
    first, second = summarizer.calls[0], summarizer.calls[1]
    assert isinstance(first[0], SystemMessage) and first[0].content == SUMMARY_PROMPT
    assert "Turn 0" in first[-1].content, "the dropped span is what gets summarized"
    assert "summary v1" in second[-1].content, "the previous summary is folded into the next one"


def test_recent_turns_stay_verbatim_and_old_ones_are_removed():
    _, _, out, last_text = run_conversation()
    msgs = out["messages"]
    assert count(msgs) <= MAX
    assert not any("Turn 0:" in m.content for m in msgs if isinstance(m, HumanMessage)), "old turns are removed from state"
    human = [m for m in msgs if isinstance(m, HumanMessage)]
    assert human[-1].content == last_text, "the latest turn is kept word for word"
    assert isinstance(msgs[-1], AIMessage) and msgs[-1].content.startswith("Noted.")
    assert out["pinned"] == PINNED
