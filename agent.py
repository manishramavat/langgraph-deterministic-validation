import json
from typing import TypedDict

from langgraph.graph import StateGraph, END
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from validator import validate_config

MAX_ATTEMPTS = 3

SYSTEM_PROMPT = (
    "You generate Kubernetes-style deployment configs as a single valid JSON object. "
    "Required fields: service_name (lowercase, starts with a letter), replicas (1-20), "
    "resources (cpu_limit 0.1-8.0, memory_limit_mb 128-16384), "
    "health_check (path starting with /, timeout_seconds, interval_seconds). "
    "Rules: timeout_seconds must be < interval_seconds; "
    "replicas > 5 requires cpu_limit >= 1.0; "
    "replicas > 10 requires memory_limit_mb >= 512. "
    "Respond with ONLY the JSON object, no markdown fences, no prose."
)


class State(TypedDict):
    request: str
    config: dict | None
    errors: list[str]
    attempts: int


llm = ChatOpenAI(model="gpt-4o", temperature=0.2)


def generate_node(state: State) -> dict:
    """Generate a config, injecting exact validation errors on retries."""
    content = f"Generate a deployment config for: {state['request']}"
    if state["errors"]:
        # The magic: feed back EXACT errors, not a vague "please review."
        content += "\n\nYour previous attempt had these errors:\n"
        content += "\n".join(f"- {e}" for e in state["errors"])
        content += "\nFix ALL of them and return the corrected JSON."

    resp = llm.invoke([
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=content),
    ])

    raw = (resp.content or "").strip()
    # Strip accidental markdown fences if the model adds them.
    if raw.startswith("```"):
        raw = raw.split("```")[1].lstrip("json").strip()

    try:
        config = json.loads(raw)
    except json.JSONDecodeError:
        config = None  # the validator node will flag this

    return {"config": config, "attempts": state["attempts"] + 1}


def validate_node(state: State) -> dict:
    """Run deterministic validation. No LLM involved."""
    if not state["config"]:
        return {"errors": ["Output was not valid JSON"]}
    _, errors = validate_config(state["config"])
    return {"errors": errors}


def route(state: State) -> str:
    """Done if valid OR retries exhausted."""
    if not state["errors"]:
        return "done"
    return "retry" if state["attempts"] < MAX_ATTEMPTS else "done"


def build_app():
    graph = StateGraph(State)
    graph.add_node("generate", generate_node)
    graph.add_node("validate", validate_node)
    graph.set_entry_point("generate")
    graph.add_edge("generate", "validate")
    graph.add_conditional_edges("validate", route, {"retry": "generate", "done": END})
    return graph.compile()


def run(request: str) -> State:
    app = build_app()
    result = app.invoke({
        "request": request,
        "config": None,
        "errors": [],
        "attempts": 0,
    })
    return result


if __name__ == "__main__":
    final = run("a high-traffic web API that needs 8 replicas")
    print(f"Attempts: {final['attempts']}")
    if final["errors"]:
        print("FAILED — escalate to a human. Remaining errors:")
        for e in final["errors"]:
            print(f"  - {e}")
    else:
        print("VALID config:")
        print(json.dumps(final["config"], indent=2))
