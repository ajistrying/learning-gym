import json

import pytest
from langchain_core.messages import AIMessage, ToolMessage

from exercise import MAX_NOTE_CHARS, MAX_PAGE, Backend, build_agent, make_tools
from fakes import ScriptedChatModel


def backend():
    orders = {f"A{i:03d}": {"customer_id": "c1", "status": "shipped", "total_cents": 1000 + i, "notes": ""}
              for i in range(12)}
    orders["B001"] = {"customer_id": "c2", "status": "delivered", "total_cents": 5000, "notes": "x" * 5000}
    return Backend(orders)


def calls(*specs):
    return AIMessage("", tool_calls=[{"name": n, "args": a, "id": f"call{i}", "type": "tool_call"}
                                     for i, (n, a) in enumerate(specs)])


def run(role, *specs, be=None):
    """The fake model makes the given tool calls in one turn, then answers. Returns (observations, model, backend)."""
    be = be or backend()
    model = ScriptedChatModel(responses=[calls(*specs), "done"])
    out = build_agent(model, be, role).invoke({"messages": [("user", "help")]})
    assert out["messages"][-1].content == "done", "tool errors are observations; the loop keeps going"
    assert len(model.calls) == 2
    tool_msgs = [m for m in out["messages"] if isinstance(m, ToolMessage)]
    assert [m.tool_call_id for m in tool_msgs] == [f"call{i}" for i in range(len(specs))]
    return [(json.loads(m.content), m.status) for m in tool_msgs], model, be


def error_code(observation):
    body, status = observation
    assert body["ok"] is False and status == "error", f"expected an error envelope, got {body}"
    assert set(body["error"]) == {"code", "message", "retryable"}
    return body["error"]["code"]


def tools_by_name(be=None):
    return {t.name: t for t in make_tools(be or backend())}


class TestSchemas:
    def test_names_descriptions_and_argument_docs(self):
        tools = tools_by_name()
        assert set(tools) == {"search_orders", "get_order", "refund_order"}
        for t in tools.values():
            assert len(t.description) >= 30, f"{t.name} needs a real description"
            props = t.tool_call_schema.model_json_schema()["properties"]
            for arg, spec in props.items():
                assert spec.get("description"), f"{t.name}.{arg} has no description"

    def test_constraints_live_in_the_schema(self):
        tools = tools_by_name()
        search = tools["search_orders"].tool_call_schema.model_json_schema()
        assert search["properties"]["limit"]["maximum"] == MAX_PAGE
        assert search["required"] == ["customer_id"]
        refund = tools["refund_order"].tool_call_schema.model_json_schema()
        assert set(refund["required"]) == {"order_id", "amount_cents", "idempotency_key"}
        assert "idempotency" in tools["refund_order"].description.lower()


class TestOutputLimits:
    def test_pagination(self):
        search = tools_by_name()["search_orders"]
        first = json.loads(search.invoke({"customer_id": "c1"}))["data"]
        assert len(first["items"]) == 5 and first["next_cursor"] == 5 and first["total"] == 12
        assert set(first["items"][0]) == {"order_id", "status", "total_cents"}, "summaries, not full records"
        last = json.loads(search.invoke({"customer_id": "c1", "cursor": 10, "limit": 5}))["data"]
        assert [i["order_id"] for i in last["items"]] == ["A010", "A011"] and last["next_cursor"] is None

    def test_large_fields_are_truncated(self):
        data = json.loads(tools_by_name()["get_order"].invoke({"order_id": "B001"}))["data"]
        assert len(data["notes"]) == MAX_NOTE_CHARS and data["notes_truncated"] is True
        small = json.loads(tools_by_name()["get_order"].invoke({"order_id": "A001"}))["data"]
        assert small["notes_truncated"] is False and small["refunded_cents"] == 0


class TestErrorContract:
    def test_not_found_is_an_observation(self):
        (obs,), _, _ = run("reader", ("get_order", {"order_id": "NOPE"}))
        assert error_code(obs) == "NOT_FOUND" and obs[0]["error"]["retryable"] is False
        assert "search_orders" in obs[0]["error"]["message"], "errors say how to recover"

    def test_success_envelope(self):
        (obs,), _, _ = run("reader", ("get_order", {"order_id": "A001"}))
        assert obs == ({"ok": True, "data": obs[0]["data"]}, "success")

    @pytest.mark.parametrize("args", [{"customer_id": "c1", "limit": 50}, {"customer_id": "c1", "limit": "lots"},
                                      {"limit": 5}])
    def test_validation_at_the_boundary(self, args):
        (obs,), _, _ = run("reader", ("search_orders", args))
        assert error_code(obs) == "INVALID_ARGUMENT"
        field = "customer_id" if "customer_id" not in args else "limit"
        assert field in obs[0]["error"]["message"], "say which argument is wrong"

    def test_outage_is_retryable(self):
        be = backend()
        be.down = True
        (obs,), _, _ = run("reader", ("get_order", {"order_id": "A001"}), be=be)
        assert error_code(obs) == "UNAVAILABLE" and obs[0]["error"]["retryable"] is True


class TestSideEffects:
    def test_retry_with_same_key_refunds_once(self):
        refund = {"order_id": "A001", "amount_cents": 500, "idempotency_key": "ticket-42-refund"}
        (a, b), _, be = run("refunds", ("refund_order", refund), ("refund_order", refund))
        assert a == b and a[0]["ok"] is True, "the retry returns the original result"
        assert len(be.refunds) == 1
        assert a[0]["data"] == {"refund_id": "R1", "order_id": "A001", "amount_cents": 500}

    def test_key_reuse_with_different_args_conflicts(self):
        key = "ticket-42-refund"
        (_, b), _, be = run("refunds", ("refund_order", {"order_id": "A001", "amount_cents": 500, "idempotency_key": key}),
                            ("refund_order", {"order_id": "A001", "amount_cents": 900, "idempotency_key": key}))
        assert error_code(b) == "IDEMPOTENCY_CONFLICT" and len(be.refunds) == 1

    def test_cannot_refund_more_than_remaining(self):
        (a, b), _, be = run("refunds",
                            ("refund_order", {"order_id": "A001", "amount_cents": 800, "idempotency_key": "key-one-1"}),
                            ("refund_order", {"order_id": "A001", "amount_cents": 800, "idempotency_key": "key-two-2"}))
        assert a[0]["ok"] is True and error_code(b) == "INVALID_ARGUMENT"
        assert "201" in b[0]["error"]["message"], "tell the model the refundable amount (1001 - 800)"
        assert len(be.refunds) == 1

    def test_short_idempotency_keys_are_rejected(self):
        (obs,), _, be = run("refunds", ("refund_order", {"order_id": "A001", "amount_cents": 1, "idempotency_key": "x"}))
        assert error_code(obs) == "INVALID_ARGUMENT" and be.refunds == {}


class TestLeastPrivilege:
    def test_reader_only_sees_read_tools(self):
        model = ScriptedChatModel(responses=["hi"])
        build_agent(model, backend(), "reader").invoke({"messages": [("user", "hi")]})
        assert model.bound_tools == ["search_orders", "get_order"]

    def test_reader_cannot_call_refund_even_if_the_model_tries(self):
        refund = {"order_id": "A001", "amount_cents": 500, "idempotency_key": "injected-123"}
        (obs, made_up), _, be = run("reader", ("refund_order", refund), ("delete_customer", {"customer_id": "c1"}))
        assert error_code(obs) == "PERMISSION_DENIED" and error_code(made_up) == "PERMISSION_DENIED"
        assert be.refunds == {}, "nothing ran"
