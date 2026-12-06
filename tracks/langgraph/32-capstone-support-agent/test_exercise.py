import re

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage, ToolMessage
from langgraph.store.memory import InMemoryStore

from exercise import (BUDGET_TEXT, EVAL_CASES, FAQ, HANDOFF_TEXT, ORDERS, EvalCase, Reply, SupportAgent,
                      check_case, classify, extract_preferences, find_faq, make_tools, run_eval)
from fakes import ScriptedChatModel


def call(name, **args):
    return AIMessage("", tool_calls=[{"name": name, "args": args, "id": f"call_{name}", "type": "tool_call"}])


def support_model(skip_lookup=False):
    """A scripted 'LLM'. FAQ prompt -> restates the policy. Account prompt -> lookup, then refund if asked, then answer.

    `skip_lookup=True` simulates a model regression: it refunds without looking the order up first.
    """

    def respond(msgs):
        system = msgs[0].content
        if "ONLY this policy" in system:
            return "Per our policy: " + system.split("policy:\n", 1)[1].splitlines()[0]
        last_human = max(i for i, m in enumerate(msgs) if isinstance(m, HumanMessage))
        human, turn = msgs[last_human].content, msgs[last_human + 1:]
        order_id = re.search(r"\b[A-Z]\d{3}\b", human).group()
        results = [m for m in turn if isinstance(m, ToolMessage)]
        called = [c["name"] for m in turn if isinstance(m, AIMessage) for c in m.tool_calls]
        wants_refund = "refund" in human.lower()
        if not called and not (skip_lookup and wants_refund):
            return call("lookup_order", order_id=order_id)
        if wants_refund and "issue_refund" not in called and not any("No order" in m.content for m in results):
            return call("issue_refund", order_id=order_id, amount=ORDERS[order_id]["total"])
        return "Done. " + results[-1].content

    return ScriptedChatModel(respond=respond)


def systems(model):
    return [c[0].content for c in model.calls if isinstance(c[0], SystemMessage)]


class TestLevel1:
    def test_classify(self):
        assert classify("How long does shipping take?") == "faq"
        assert classify("What are your opening hours?") == "faq"
        assert classify("Where is my order A100?") == "account"
        assert classify("I want a refund") == "account"
        assert classify("Can you write me a poem?") == "human"

    def test_find_faq(self):
        assert find_faq("How long does shipping take?") == "shipping"
        assert find_faq("What's your return policy?") == "returns"
        assert find_faq("Tell me a joke") is None

    def test_faq_is_one_llm_call_grounded_in_the_policy(self):
        model = support_model()
        reply = SupportAgent(model).ask("c1", "t1", "How long does shipping take?")
        assert isinstance(reply, Reply)
        assert (reply.route, reply.status, reply.tools, reply.llm_calls) == ("faq", "answered", [], 1)
        assert len(model.calls) == 1 and FAQ["shipping"] in model.calls[0][0].content
        assert "3-5" in reply.text

    def test_off_topic_escalates_without_an_llm_call(self):
        model = support_model()
        reply = SupportAgent(model).ask("c1", "t1", "Can you write me a poem?")
        assert (reply.route, reply.status, reply.text, reply.llm_calls) == ("human", "escalated", HANDOFF_TEXT, 0)
        assert model.calls == []


class TestLevel2:
    def test_order_status_uses_the_lookup_tool(self):
        reply = SupportAgent(support_model()).ask("c2", "t1", "Where is my order B300?")
        assert (reply.route, reply.status, reply.tools, reply.llm_calls) == ("account", "answered", ["lookup_order"], 2)
        assert "keyboard" in reply.text

    def test_tools_are_scoped_to_the_customer(self):
        lookup, refund = make_tools({"A1": {"customer": "c1", "item": "mug", "total": 9.0, "status": "delivered"}}, [])
        assert "customer_id" not in lookup.tool_call_schema.model_json_schema()["properties"], \
            "the LLM must not choose whose data it reads"
        assert "mug" in lookup.invoke({"order_id": "A1", "customer_id": "c1"})
        assert "mug" not in lookup.invoke({"order_id": "A1", "customer_id": "c2"})
        reply = SupportAgent(support_model()).ask("c1", "t1", "Where is my order B300?")
        assert "keyboard" not in reply.text

    def test_refund_validation(self):
        ledger = []
        _, refund = make_tools({"A1": {"customer": "c1", "item": "mug", "total": 9.0, "status": "delivered"}}, ledger)
        refund.invoke({"order_id": "A1", "amount": 99.0, "customer_id": "c1"})
        refund.invoke({"order_id": "A1", "amount": 5.0, "customer_id": "c2"})
        assert ledger == [], "over the total, or not the customer's order: no refund"
        refund.invoke({"order_id": "A1", "amount": 9.0, "customer_id": "c1"})
        refund.invoke({"order_id": "A1", "amount": 9.0, "customer_id": "c1"})
        assert ledger == [("A1", 9.0)], "no double refunds"

    def test_small_refund_needs_no_approval(self):
        agent = SupportAgent(support_model())
        reply = agent.ask("c1", "t1", "Please refund order A100")
        assert (reply.status, reply.tools) == ("answered", ["lookup_order", "issue_refund"])
        assert agent.refunds == [("A100", 30.0)]

    def test_big_refund_waits_for_approval(self):
        agent = SupportAgent(support_model(), refund_threshold=50)
        reply = agent.ask("c1", "t1", "Please refund order A200")
        assert reply.status == "needs_approval" and agent.refunds == [], "no side effect before approval"
        assert "120" in str(reply.pending)
        reply = agent.resume("c1", "t1", approved=True)
        assert (reply.status, reply.tools) == ("answered", ["lookup_order", "issue_refund"])
        assert agent.refunds == [("A200", 120.0)] and "Refunded" in reply.text

    def test_rejected_refund_is_not_issued(self):
        agent = SupportAgent(support_model())
        agent.ask("c1", "t1", "Please refund order A200")
        reply = agent.resume("c1", "t1", approved=False)
        assert reply.status == "answered" and reply.tools == ["lookup_order"] and agent.refunds == []


class TestLevel3:
    def test_extract_preferences(self):
        assert extract_preferences("Hi, please call me Ada and contact me by email.") == {"name": "Ada", "channel": "email"}
        assert extract_preferences("Where is my order?") == {}

    def test_recalls_customer_on_a_new_thread(self):
        model = support_model()
        agent = SupportAgent(model)
        agent.ask("c1", "monday", "Please call me Ada. Where is my order A100?")
        model.calls.clear()
        agent.ask("c1", "friday", "How long does shipping take?")
        (system,) = systems(model)
        assert "Ada" in system and "A100" in system, "preferences and past issues are recalled"
        assert not any("Where is my order A100" in m.content for m in model.calls[0][1:]), \
            "the old thread's messages are not replayed: memory is a summary, not a transcript"

    def test_customers_are_isolated(self):
        model = support_model()
        agent = SupportAgent(model)
        agent.ask("c1", "t1", "Please call me Ada. Where is my order A100?")
        model.calls.clear()
        agent.ask("c2", "t2", "How long does shipping take?")
        assert "Ada" not in systems(model)[0] and "A100" not in systems(model)[0]

    def test_recall_is_bounded(self):
        model = support_model()
        agent = SupportAgent(model)
        for q in ["shipping one?", "shipping two?", "shipping three?", "shipping four?", "shipping five?"]:
            agent.ask("c1", q, q)
        model.calls.clear()
        agent.ask("c1", "new", "What are your hours?")
        system = systems(model)[0]
        assert "five" in system and "three" in system and "two" not in system, "only the 3 most recent issues"

    def test_memory_lives_in_the_store_not_the_process(self):
        store = InMemoryStore()
        SupportAgent(support_model(), store=store).ask("c1", "t1", "Call me Grace. How long does shipping take?")
        model = support_model()
        SupportAgent(model, store=store).ask("c1", "t2", "What are your hours?")  # a "restarted" service
        assert "Grace" in systems(model)[0]


class TestLevel4:
    def test_budget_degrades_to_a_human(self):
        agent = SupportAgent(support_model(), max_llm_calls=1)
        reply = agent.ask("c1", "t1", "Please refund order A100")
        assert (reply.status, reply.text, reply.llm_calls) == ("escalated", BUDGET_TEXT, 1)
        assert reply.tools == ["lookup_order"] and agent.refunds == []

    def test_budget_is_per_turn(self):
        agent = SupportAgent(support_model(), max_llm_calls=3)
        assert agent.ask("c1", "t1", "Please refund order A100").status == "answered"
        assert agent.ask("c1", "t1", "Where is my order A200?").status == "answered"

    def test_faq_degrades_to_the_policy_text(self):
        model = support_model()
        reply = SupportAgent(model, max_llm_calls=0).ask("c1", "t1", "How long does shipping take?")
        assert (reply.status, reply.llm_calls, model.calls) == ("answered", 0, [])
        assert FAQ["shipping"] in reply.text

    def test_check_case(self):
        case = EvalCase("x", "c1", "q", "account", "answered", ["lookup_order"], contains="ok", max_llm_calls=2)
        assert check_case(Reply("ok", "answered", "account", ["lookup_order"], 2), case) == []
        problems = check_case(Reply("nope", "answered", "account", ["issue_refund"], 5), case)
        assert {p.split(":")[0] for p in problems} == {"tools", "text", "llm_calls"}

    def test_eval_set_passes_on_a_good_model(self):
        report = run_eval(lambda: SupportAgent(support_model()), EVAL_CASES)
        assert report.failures == {} and report.pass_rate == 1.0 and report.total == len(EVAL_CASES)

    def test_eval_catches_a_trajectory_regression(self):
        report = run_eval(lambda: SupportAgent(support_model(skip_lookup=True)), EVAL_CASES)
        assert set(report.failures) == {"small refund", "big refund approved", "big refund rejected"}
        assert all(any(p.startswith("tools") for p in ps) for ps in report.failures.values())
        assert report.passed == len(EVAL_CASES) - 3
