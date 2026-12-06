from langchain_core.messages import HumanMessage, SystemMessage
from langgraph.checkpoint.memory import InMemorySaver

from exercise import Context, ask, build_graph, respond
from fakes import ScriptedChatModel


def test_node_reads_dependencies_from_runtime_context():
    model = ScriptedChatModel(responses=["Graphs are state machines."])
    graph = build_graph()
    assert ask(graph, "What is LangGraph?", Context(user_id="ana", model=model)) == "Graphs are state machines."
    system, human = model.calls[0]
    assert isinstance(system, SystemMessage)
    assert system.content == "You are helping user ana. Answer in at most 20 words."
    assert isinstance(human, HumanMessage) and human.content == "What is LangGraph?"


def test_one_compiled_graph_serves_many_users_and_models():
    graph = build_graph()  # compiled once, like at app start-up
    terse = ScriptedChatModel(responses=["one two three four five"])
    chatty = ScriptedChatModel(responses=["alpha beta gamma"])
    assert ask(graph, "q", Context(user_id="bo", model=terse, max_words=2)) == "one two"
    assert ask(graph, "q", Context(user_id="cy", model=chatty)) == "alpha beta gamma"
    assert "user bo" in terse.calls[0][0].content and "at most 2 words" in terse.calls[0][0].content
    assert "user cy" in chatty.calls[0][0].content
    assert len(terse.calls) == 1 and len(chatty.calls) == 1, "each run must use its own context's model"


def test_context_is_not_state():
    saver = InMemorySaver()
    graph = build_graph(saver)
    ask(graph, "hi", Context(user_id="dee", model=ScriptedChatModel(responses=["hello"])), thread_id="t1")
    saved = graph.get_state({"configurable": {"thread_id": "t1"}}).values
    assert saved == {"question": "hi", "answer": "hello"}, "user_id/model must not be checkpointed"


def test_respond_signature_uses_runtime():
    import inspect
    params = list(inspect.signature(respond).parameters)
    assert params == ["state", "runtime"], "inject dependencies with a `runtime: Runtime[Context]` parameter"
    assert build_graph().builder.context_schema is Context
