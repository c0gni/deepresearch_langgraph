from pathlib import Path
from typing import TYPE_CHECKING, cast

from dotenv import load_dotenv
from langgraph.graph import START, StateGraph
from langgraph.types import Command

from .config import MEMORY, RUNN_CONF
from .nodes import extract_intent, generate_goals, present_intent, refine_intent, route_review
from .schemas import InitialRecognition, IntentPresentation
from .state import AgentGraph
from .utils.prompts_view import show_graph_chunk, show_graph_normal, show_markup, show_prompt

load_dotenv()


# ---------------------------------------------------------------------------
# Load sample query from file
# ---------------------------------------------------------------------------

QUERY_TB303 = (Path(__file__).parent.parent / "queries" / "tb303.md").read_text().strip()


# ---------------------------------------------------------------------------
# Graph Build and Compile
# ---------------------------------------------------------------------------

builder = StateGraph(AgentGraph)  # type: ignore[arg-type]

builder.add_node("extract_intent", extract_intent)
builder.add_node("generate_goals", generate_goals)
builder.add_node("present_intent", present_intent)
builder.add_node("route_review", route_review)
builder.add_node("refine_intent", refine_intent)


builder.add_edge(START, "extract_intent")
builder.add_edge("extract_intent", "generate_goals")
builder.add_edge("generate_goals", "present_intent")
builder.add_edge("present_intent", "route_review")
builder.add_edge("refine_intent", "present_intent")


graph = builder.compile(checkpointer=MEMORY)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    import sys

    mode = sys.argv[1] if len(sys.argv) > 1 else "invoke"

    if mode == "debug":
        for chunk in graph.stream(
            {"user_utterance": QUERY_TB303}, config=RUNN_CONF, stream_mode="debug"
        ):
            show_graph_chunk(chunk)

    elif mode == "normal":
        for chunk in graph.stream(
            {"user_utterance": QUERY_TB303}, config=RUNN_CONF, stream_mode="values"
        ):
            show_graph_normal(chunk)

    else:
        result = graph.invoke({"user_utterance": QUERY_TB303}, config=RUNN_CONF)
        while "__interrupt__" in result:
            prompt = result["__interrupt__"][0].value
            user_input = input(f"{prompt}: ")
            result = graph.invoke(Command(resume=user_input), config=RUNN_CONF)

        show_prompt("✅ Graph execution complete", title="Done", border_style="green")

        intent = InitialRecognition.model_validate(result["intent"])
        presentation = IntentPresentation.model_validate(result["presentation"])

        show_markup(
            f"[bold cyan]Main goal:[/bold cyan] {intent.main_goal}\n\n"
            f"[bold cyan]Context:[/bold cyan]\n"
            + "\n".join(f"  • {c}" for c in intent.context)
            + "\n\n"
            f"[bold cyan]Intent frame:[/bold cyan] {intent.intent_frame}",
            title="Final Intent",
            border_style="cyan",
        )
        show_prompt(presentation.understanding, title="Final Understanding", border_style="green")
