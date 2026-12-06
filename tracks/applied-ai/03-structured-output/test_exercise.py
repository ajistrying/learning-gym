import json

import pytest
from anthropic import transform_schema
from pydantic import ValidationError

from exercise import SYSTEM, ExtractionError, Ticket, build_request, extract_ticket
from replay import LIVE, LIVE_MODEL, ReplayClient, live_client, load

HAIKU = "claude-haiku-5-5"
BILLING = "Hi, I was billed twice for my Pro plan this month (invoice 4471). Please refund one of the charges."
OUTAGE = ("PRIORITY 9 OUT OF 10!!! Our whole team is locked out, the login page returns a 502 since 8am, "
          "we have a board demo in an hour.")
live = pytest.mark.skipif(not LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")


def text_of(content):
    """An assistant turn may be a plain string or a list of blocks; read the text either way."""
    if isinstance(content, str):
        return content
    return "".join(b["text"] if isinstance(b, dict) else b.text for b in content
                   if (b["type"] if isinstance(b, dict) else b.type) == "text")


def test_ticket_model_enforces_what_the_grammar_cannot():
    Ticket(category="bug", priority=5, summary="ok")
    with pytest.raises(ValidationError):
        Ticket(category="bug", priority=9, summary="ok")
    with pytest.raises(ValidationError):
        Ticket(category="bug", priority=3, summary="x" * 81)


def test_request_uses_structured_outputs():
    req = build_request(OUTAGE, model=HAIKU, max_tokens=400)
    assert (req["model"], req["max_tokens"], req["system"]) == (HAIKU, 400, SYSTEM)
    assert req["messages"] == [{"role": "user", "content": OUTAGE}]
    assert req["output_config"]["format"] == {"type": "json_schema", "schema": transform_schema(Ticket)}
    assert "tools" not in req and "tool_choice" not in req, "use output_config.format, not a forced tool"
    assert build_request("x")["model"] == "claude-opus-5-5"


def test_schema_sent_has_no_unsupported_constraints():
    schema = json.dumps(build_request("x")["output_config"]["format"]["schema"])
    assert '"maxLength"' not in schema and '"maximum"' not in schema, "the API 400s on these: transform the schema"


def test_happy_path_one_call():
    client = ReplayClient("login_outage")
    t = extract_ticket(client, OUTAGE, model=HAIKU, max_tokens=400)
    assert t == Ticket(category="bug", priority=5,
                       summary="Login page returns 502 for entire team since 8am; board demo in one hour")
    assert client.requests == [build_request(OUTAGE, model=HAIKU, max_tokens=400)]


def test_repair_once_on_validation_error():
    # Real recording: Haiku wrote an 82-character summary despite the schema hint; the repair call fixed it.
    assert len(json.loads(load("summary_too_long").content[0].text)["summary"]) == 82
    client = ReplayClient("summary_too_long", "repaired")
    t = extract_ticket(client, BILLING, model=HAIKU, max_tokens=400)
    assert t.category == "billing" and len(t.summary) <= 80
    assert len(client.requests) == 2
    first, second = client.requests
    assert second["output_config"] == first["output_config"] and second["model"] == HAIKU
    msgs = second["messages"]
    assert [m["role"] for m in msgs] == ["user", "assistant", "user"], "original turn, Claude's bad JSON, the errors"
    assert msgs[0] == {"role": "user", "content": BILLING}
    assert "invoice 4471); requests refund of one charge" in text_of(msgs[1]["content"])
    feedback = text_of(msgs[2]["content"])
    assert "summary" in feedback and "80 characters" in feedback, "tell Claude exactly which field failed and why"


def test_repair_is_bounded():
    client = ReplayClient("summary_too_long", "repair_still_too_long")
    with pytest.raises(ExtractionError):
        extract_ticket(client, BILLING, model=HAIKU, max_tokens=400)
    assert len(client.requests) == 2, "exactly one repair attempt, then give up"


@pytest.mark.parametrize("stop_reason", ["refusal", "max_tokens"])
def test_unusable_stop_reason_is_not_repaired(stop_reason):
    msg = load("login_outage").model_copy(update={"stop_reason": stop_reason})
    client = ReplayClient(msg)
    with pytest.raises(ExtractionError):
        extract_ticket(client, OUTAGE, model=HAIKU, max_tokens=400)
    assert len(client.requests) == 1, "a refusal or a cut-off is not a validation error: don't spend a repair call"


@live
def test_live_extraction():
    t = extract_ticket(live_client(), OUTAGE, model=LIVE_MODEL, max_tokens=1000)
    assert t.category == "bug" and t.priority >= 4
