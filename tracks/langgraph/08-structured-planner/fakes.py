"""A tiny scripted chat model for offline, deterministic tests.

Real chat models (ChatAnthropic, ...) are drop-in replacements: everything here goes through the
standard LangChain chat model interface (invoke, bind_tools, with_structured_output).
"""
from typing import Any, Callable

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import AIMessage, BaseMessage
from langchain_core.outputs import ChatGeneration, ChatResult
from pydantic import Field


class ScriptedChatModel(BaseChatModel):
    """Replies with `responses` in order (str or AIMessage), or with `respond(messages)` if given.

    `calls` records the messages of every call; `bound_tools` the names passed to bind_tools.
    """

    responses: list = Field(default_factory=list)
    respond: Callable[[list[BaseMessage]], Any] | None = None
    calls: list = Field(default_factory=list)
    bound_tools: list = Field(default_factory=list)

    @property
    def _llm_type(self) -> str:
        return "scripted"

    def bind_tools(self, tools, **kwargs):
        self.bound_tools = [getattr(t, "name", None) or getattr(t, "__name__", str(t)) for t in tools]
        return self  # same object, so the script and the call log are shared

    def _generate(self, messages, stop=None, run_manager=None, **kwargs) -> ChatResult:
        self.calls.append(list(messages))
        if self.respond is not None:
            out = self.respond(list(messages))
        elif self.responses:
            out = self.responses.pop(0)
        else:
            raise RuntimeError(f"ScriptedChatModel ran out of responses after {len(self.calls) - 1} calls")
        msg = AIMessage(content=out) if isinstance(out, str) else out
        return ChatResult(generations=[ChatGeneration(message=msg)])
