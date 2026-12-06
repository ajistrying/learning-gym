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
    {
        "name": "to_fahrenheit",
        "description": "Convert a temperature from Celsius to Fahrenheit.",
        "input_schema": {
            "type": "object",
            "properties": {"celsius": {"type": "number"}},
            "required": ["celsius"],
        },
    },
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
    results = []
    for block in content:
        if block.type != "tool_use":
            continue
        result = {"type": "tool_result", "tool_use_id": block.id}
        try:
            result["content"] = str(handlers[block.name](**block.input))
        except KeyError:
            result |= {"content": f"Unknown tool: {block.name}", "is_error": True}
        except Exception as e:  # the model sees the error and can recover; the loop keeps going
            result |= {"content": str(e), "is_error": True}
        results.append(result)
    return results


def run_agent(client, question: str, *, tools=TOOLS, handlers=HANDLERS, model: str = MODEL,
              max_tokens: int = 1024, max_iterations: int = 5) -> AgentResult:
    messages = [{"role": "user", "content": question}]
    for i in range(1, max_iterations + 1):
        response = client.messages.create(model=model, max_tokens=max_tokens, tools=tools, messages=messages)
        messages.append({"role": "assistant", "content": response.content})
        if response.stop_reason != "tool_use":
            text = "".join(b.text for b in response.content if b.type == "text")
            return AgentResult(text, response.stop_reason, i, messages)
        messages.append({"role": "user", "content": execute_tool_calls(response.content, handlers)})
    raise MaxIterationsExceeded(f"no final answer after {max_iterations} model calls")
