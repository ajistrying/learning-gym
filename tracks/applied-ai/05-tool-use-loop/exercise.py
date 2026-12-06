from dataclasses import dataclass

MODEL = "claude-haiku-5-5"

# Tool definitions: what the model sees. A name, a description that says WHEN to use it, and a JSON schema.
TOOLS = [
    {
        "name": "get_weather",
        "description": "Get the current weather for one city. Call it once per city; it only knows a few cities.",
        "input_schema": {
            "type": "object",
            "properties": {"city": {"type": "string", "description": "City name, e.g. Paris"}},
            "required": ["city"],
        },
    },
    # TODO: add the "to_fahrenheit" tool: one required number argument, "celsius".
]

WEATHER = {"paris": "18C, light rain", "tokyo": "24C, sunny", "lima": "16C, overcast"}


def get_weather(city: str) -> str:
    try:
        return WEATHER[city.strip().lower()]
    except KeyError:
        raise ValueError(f"Unknown city {city!r}. Known cities: Paris, Tokyo, Lima.") from None


def to_fahrenheit(celsius: float) -> str:
    return f"{celsius * 9 / 5 + 32:.1f}F"


HANDLERS = {"get_weather": get_weather, "to_fahrenheit": to_fahrenheit}


class MaxIterationsExceeded(RuntimeError):
    pass


@dataclass
class AgentResult:
    text: str
    stop_reason: str
    iterations: int  # number of API calls made
    messages: list


def execute_tool_calls(content, handlers=HANDLERS) -> list[dict]:
    """Run every tool_use block in `content`; return one tool_result dict per call (same order, matching id).
    Unknown tools and handler exceptions become results with is_error=True instead of crashing."""
    raise NotImplementedError


def run_agent(client, question: str, *, tools=TOOLS, handlers=HANDLERS, model: str = MODEL,
              max_tokens: int = 1024, max_iterations: int = 5) -> AgentResult:
    """The agentic loop: call the model; while it stops for tool_use, run the tools and send the results back.
    Raise MaxIterationsExceeded after `max_iterations` model calls without a final answer."""
    raise NotImplementedError
