import copy
import json

import pytest
from anthropic.types import MessageTokensCount

from exercise import ContextTooLong, Conversation
from replay import FIXTURES, LIVE, LIVE_MODEL, ReplayClient, live_client, load

HAIKU = "claude-haiku-5-5"
live = pytest.mark.skipif(not LIVE, reason="live API test: set GYM_LIVE=1 (costs money)")


class Client(ReplayClient):
    """ReplayClient + messages.count_tokens. `counts`: recorded count fixtures to replay in order; otherwise a fake
    tokenizer (1 token per character of system + message text) so trimming tests are easy to reason about."""

    def __init__(self, *responses, counts=()):
        super().__init__(*responses)
        self.count_requests, counts = [], list(counts)
        create = self.messages.create

        def count_tokens(**kw):
            self.count_requests.append(copy.deepcopy(kw))
            if counts:
                return MessageTokensCount.model_validate(json.loads((FIXTURES / f"{counts.pop(0)}.json").read_text()))
            return MessageTokensCount(input_tokens=len(kw.get("system") or "")
                                      + sum(len(m["content"]) for m in kw["messages"]))

        self.messages.create = lambda **kw: create(**copy.deepcopy(kw))  # snapshot: your list keeps changing
        self.messages.count_tokens = count_tokens


TURN1 = "My name is Ada and I work on compilers. Say hi."
TURN2 = "What is my name and what do I work on?"


def test_two_turns_send_the_whole_history():
    client = Client("turn1", "turn2", counts=["count1", "count2"])
    conv = Conversation(client, system="Be brief.", model=HAIKU, max_tokens=300)
    assert conv.send(TURN1).startswith("Hi Ada!")
    assert conv.send(TURN2) == "Your name is Ada, and you work on compilers."
    first, second = client.requests
    assert first == {"model": HAIKU, "max_tokens": 300, "system": "Be brief.",
                     "messages": [{"role": "user", "content": TURN1}]}
    assert [m["role"] for m in second["messages"]] == ["user", "assistant", "user"], "the API is stateless"
    assert second["messages"][1]["content"] == load("turn1").content[0].text
    assert [m["role"] for m in conv.messages] == ["user", "assistant", "user", "assistant"]


def test_count_tokens_matches_what_the_call_is_billed():
    # Recorded: count_tokens before each call equals usage.input_tokens of that call.
    client = Client("turn1", "turn2", counts=["count1", "count2"])
    conv = Conversation(client, system="Be brief.", model=HAIKU, max_tokens=300)
    conv.send(TURN1)
    conv.send(TURN2)
    assert [r["messages"] for r in client.count_requests] == [r["messages"] for r in client.requests]
    assert client.count_requests[0] == {"model": HAIKU, "system": "Be brief.",
                                        "messages": [{"role": "user", "content": TURN1}]}
    assert load("turn2").usage.input_tokens == 86 == MessageTokensCount.model_validate(
        json.loads((FIXTURES / "count2.json").read_text())).input_tokens


def test_count_tokens_without_system():
    client = Client(counts=["count1"])
    conv = Conversation(client, model=HAIKU)
    conv.messages = [{"role": "user", "content": "hi"}]
    assert conv.count_tokens() == 33
    assert "system" not in client.count_requests[0]


def history(*pairs):
    return [m for u, a in pairs for m in ({"role": "user", "content": u}, {"role": "assistant", "content": a})]


def test_trim_drops_oldest_pairs_until_it_fits():
    client = Client("turn2")
    conv = Conversation(client, model=HAIKU, max_input_tokens=30)
    conv.messages = history(("a" * 10, "b" * 10), ("c" * 5, "d" * 5), ("e" * 3, "f" * 3))
    conv.send("g" * 4)  # total 44 -> drop pair 1 -> 24 fits
    sent = client.requests[0]["messages"]
    assert [m["content"] for m in sent] == ["c" * 5, "d" * 5, "e" * 3, "f" * 3, "g" * 4]
    assert sent[0]["role"] == "user", "history must start with a user turn"


def test_no_trim_when_it_fits():
    client = Client("turn2")
    conv = Conversation(client, model=HAIKU, max_input_tokens=1000)
    conv.messages = history(("a", "b"), ("c", "d"))
    conv.send("e")
    assert len(client.requests[0]["messages"]) == 5


def test_trim_counts_the_system_prompt():
    client = Client("turn2")
    conv = Conversation(client, system="s" * 20, model=HAIKU, max_input_tokens=30)
    conv.messages = history(("a" * 4, "b" * 4))
    conv.send("c" * 4)  # 20 + 12 = 32 > 30 -> drop the pair
    assert [m["content"] for m in client.requests[0]["messages"]] == ["c" * 4]


def test_newest_message_too_long_raises_and_rolls_back():
    client = Client()
    conv = Conversation(client, model=HAIKU, max_input_tokens=10)
    with pytest.raises(ContextTooLong):
        conv.send("x" * 50)
    assert client.requests == [] and conv.messages == []


def test_failed_turn_leaves_history_unchanged():
    cut = load("turn2").model_copy(update={"stop_reason": "max_tokens"})
    client = Client("turn1", cut, "turn2")
    conv = Conversation(client, model=HAIKU, max_tokens=300)
    conv.send(TURN1)
    before = copy.deepcopy(conv.messages)
    with pytest.raises(Exception):
        conv.send(TURN2)
    assert conv.messages == before, "a failed turn must not leave a dangling user message"
    conv.send(TURN2)
    assert [m["role"] for m in conv.messages] == ["user", "assistant", "user", "assistant"]


def test_api_error_rolls_back_too():
    client = Client(RuntimeError("503"))
    conv = Conversation(client, model=HAIKU)
    with pytest.raises(RuntimeError):
        conv.send("hi")
    assert conv.messages == []


@live
def test_live_memory_across_turns():
    conv = Conversation(live_client(), system="Be brief.", model=LIVE_MODEL, max_tokens=300)
    conv.send(TURN1)
    assert "Ada" in conv.send("What is my name?")
    assert 0 < conv.count_tokens() < 1000
