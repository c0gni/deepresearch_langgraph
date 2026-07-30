import subprocess
from typing import TYPE_CHECKING, cast

from dotenv import load_dotenv
from langgraph.graph import START, StateGraph
from langgraph.types import Command

from .config import MEMORY, RUNN_CONF
from .nodes import extract_intent, present_intent, refine_intent, route_review
from .prompts import QUERY_TB303
from .state import AgentGraph

if TYPE_CHECKING:
    from .schemas import InitialRecognition, IntentPresentation

load_dotenv()


# ---------------------------------------------------------------------------
# Graph Build and Compile
# ---------------------------------------------------------------------------

builder = StateGraph(AgentGraph)  # type: ignore[arg-type]

builder.add_node("extract_intent", extract_intent)
builder.add_node("present_intent", present_intent)
builder.add_node("route_review", route_review)
builder.add_node("refine_intent", refine_intent)


builder.add_edge(START, "extract_intent")
builder.add_edge("extract_intent", "present_intent")
builder.add_edge("present_intent", "route_review")
builder.add_edge("refine_intent", "present_intent")


graph = builder.compile(checkpointer=MEMORY)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    result = graph.invoke({"user_utterance": QUERY_TB303}, config=RUNN_CONF)
    while "__interrupt__" in result:
        prompt = result["__interrupt__"][0].value
        user_input = input(f"{prompt}: ")
        result = graph.invoke(Command(resume=user_input), config=RUNN_CONF)
    print("\n===DONE===")

    g = graph.get_graph().draw_mermaid()

    proc = subprocess.run(
        ["mmdc", "-i", "-", "-o", "-", "-e", "png"],
        input=g.encode(),
        capture_output=True,
    )
    subprocess.run(["feh", "-"], input=proc.stdout)

    intent = cast("InitialRecognition", result["intent"])
    presentation = cast("IntentPresentation", result["presentation"])
    print(f"{'\n' * 2}=== INTENT ===\n")
    print(f"Main goal: {intent.main_goal}")
    print(f"Intermediate goals: {intent.goals}")
    print(f"Context: {intent.context}")
    print(f"Intent frame: {intent.intent_frame}")
