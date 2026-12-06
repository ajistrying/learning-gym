from langchain_core.messages import AIMessage, HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.store.memory import InMemoryStore

from exercise import DAY, Context, Fact, build_graph, namespace, recall, remember
from fakes import ScriptedChatModel

T0 = 1_800_000_000.0


def extraction(*facts):
    args = {"facts": [dict(f) for f in facts]}
    return AIMessage("", tool_calls=[{"name": "Extraction", "args": args, "id": "x", "type": "tool_call"}])


def fact(key, value, ttl_days=None):
    return {"key": key, "value": value, "ttl_days": ttl_days}


class Harness:
    def __init__(self):
        self.store = InMemoryStore()
        self.model = ScriptedChatModel(respond=lambda msgs: f"(reply to: {msgs[-1].content})")
        self.extractor = ScriptedChatModel(responses=[])
        self.graph = build_graph(self.model, self.extractor, InMemorySaver(), self.store)

    def say(self, user, thread, text, *facts, now=T0):
        self.extractor.responses.append(extraction(*facts))
        cfg = {"configurable": {"thread_id": thread}}
        return self.graph.invoke({"messages": [HumanMessage(text)]}, cfg, context=Context(user_id=user, now=now))

    def system_prompt(self):
        system = self.model.calls[-1][0]
        assert isinstance(system, SystemMessage)
        return system.content


def test_remember_and_recall_are_namespaced_and_keyed():
    store = InMemoryStore()
    remember(store, "a", [Fact(key="diet", value="vegetarian")], T0)
    remember(store, "a", [Fact(key="diet", value="pescatarian")], T0)
    assert recall(store, "a", T0) == {"diet": "pescatarian"}, "same key updates, never appends"
    assert len(store.search(namespace("a"))) == 1
    assert recall(store, "b", T0) == {}
    remember(store, "a", [Fact(key="diet", value=None)], T0)
    assert recall(store, "a", T0) == {}, "value=None forgets the key"


def test_expired_memories_are_not_recalled_and_get_deleted():
    store = InMemoryStore()
    remember(store, "a", [Fact(key="trip", value="in Lisbon this week", ttl_days=7), Fact(key="name", value="Ada")], T0)
    assert recall(store, "a", T0 + 6 * DAY) == {"name": "Ada", "trip": "in Lisbon this week"}
    assert recall(store, "a", T0 + 8 * DAY) == {"name": "Ada"}
    assert store.get(namespace("a"), "trip") is None, "expired items are cleaned up, not just hidden"


def test_short_term_memory_is_the_thread():
    h = Harness()
    h.say("a", "t1", "hi")
    h.say("a", "t1", "what did I say?")
    assert [m.content for m in h.model.calls[-1][1:]] == ["hi", "(reply to: hi)", "what did I say?"]
    h.say("a", "t2", "new chat")
    assert [m.content for m in h.model.calls[-1][1:]] == ["new chat"], "a new thread starts empty"


def test_long_term_memory_crosses_threads():
    h = Harness()
    h.say("a", "t1", "I'm vegetarian, by the way", fact("diet", "vegetarian"))
    assert h.store.get(namespace("a"), "diet").value["value"] == "vegetarian"
    h.say("a", "t2", "Suggest a dinner")
    assert "diet: vegetarian" in h.system_prompt(), "recalled into the system prompt on a new thread"
    assert "I'm vegetarian" not in str(h.model.calls[-1]), "the old thread's messages are not loaded"


def test_extractor_sees_current_memories_and_only_the_user_message():
    h = Harness()
    h.say("a", "t1", "I'm vegetarian", fact("diet", "vegetarian"))
    h.say("a", "t2", "Actually I eat fish now", fact("diet", "pescatarian"))
    call = h.extractor.calls[-1]
    assert isinstance(call[0], SystemMessage) and "diet: vegetarian" in call[0].content, \
        "the extractor must see existing memories to update instead of duplicating"
    assert isinstance(call[-1], HumanMessage) and call[-1].content == "Actually I eat fish now"
    assert h.extractor.bound_tools == ["Extraction"]
    assert [i.key for i in h.store.search(namespace("a"))] == ["diet"]
    h.say("a", "t3", "Ideas?")
    assert "diet: pescatarian" in h.system_prompt() and "vegetarian" not in h.system_prompt()


def test_users_are_isolated():
    h = Harness()
    h.say("a", "t1", "My name is Ada and I'm allergic to nuts", fact("name", "Ada"), fact("allergies", "nuts"))
    h.say("b", "t9", "Suggest a snack")
    assert "Ada" not in h.system_prompt() and "nuts" not in h.system_prompt()
    assert "(none)" in h.system_prompt()
    assert "Ada" not in h.extractor.calls[-1][0].content, "user B's extractor never sees user A's memories"
    assert h.store.search(namespace("b")) == []


def test_forgetting_and_expiry_through_the_graph():
    h = Harness()
    h.say("a", "t1", "I'm in Lisbon this week, and I'm vegan", fact("trip", "Lisbon", 7), fact("diet", "vegan"))
    h.say("a", "t2", "Please forget my diet", fact("diet", None), now=T0 + DAY)
    assert "trip: Lisbon" in h.extractor.calls[-1][0].content
    h.say("a", "t3", "Plan my week", now=T0 + 10 * DAY)
    assert "Lisbon" not in h.system_prompt() and "vegan" not in h.system_prompt()
    assert h.store.search(namespace("a")) == []
