from typing import cast
from typing_extensions import TypedDict, NotRequired
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt
from langchain_deepseek import ChatDeepSeek
from prompts import (
    INTENT_PROMPT, DECOMPOSE_PROMPT,
    QUERY_TB303, InitialRecognition
)

load_dotenv()

llm = ChatDeepSeek(model="deepseek-v4-flash",
                   extra_body={
                   "thinking":
                  {"type": "disabled"}
    },)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    user_utterance: str
    intent: InitialRecognition




# ---------------------------------------------------------------------------
# Nodes
# ---------------------------------------------------------------------------

def extract_intent(state: AgentState) -> dict:
    """Stage 1: extract structured user intent from raw query."""
    messages = INTENT_PROMPT.format_messages(user_query=state["user_utterance"])
    intent = cast(InitialRecognition, llm.with_structured_output(InitialRecognition).invoke(messages))
    return {"intent": intent}


# def decompose_query(state: AgentState) -> dict:
#     """Stage 2: decompose intent into parallel research vectors."""
#     intent = cast(UserIntent, state.get("intent"))
#     messages = DECOMPOSE_PROMPT.format_messages(
#         goal=intent.goal,
#         domain=intent.domain,
#         output_type=intent.output_type,
#         constraints=", ".join(intent.constraints),
#         assumed_constraints=", ".join(intent.open_questions),
#         user_query=state["user_utterance"],
#     )
#     plan = cast(ResearchPlan, llm.with_structured_output(ResearchPlan).invoke(messages))
#     return {"plan": plan}


# ---------------------------------------------------------------------------
# Graph
# ---------------------------------------------------------------------------

builder = StateGraph(AgentState)  # type: ignore[arg-type]

builder.add_node("extract_intent", extract_intent)
# builder.add_node("decompose_query", decompose_query)

builder.add_edge(START, "extract_intent")
builder.add_edge("extract_intent", END)
# builder.add_edge("extract_intent", "decompose_query")
# builder.add_edge("decompose_query", END)

graph = builder.compile()


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    result = graph.invoke({"user_utterance": QUERY_TB303})

    intent = cast(InitialRecognition, result["intent"])


    print("\n=== INTENT ===")
    print(f"Cel główny: {intent.main_goal}")
    print(f"Cele poboczne: {intent.intermediate_goals}")
    print(f"Kontekst: {intent.context}")
    print(f"Forma: {intent.intent_frame}")

    # print(f"\n=== RESEARCH PLAN ({len(plan.vectors)} vectors) ===")
    # for v in plan.vectors:
    #     print(f"[{v.depth.upper()}] {v.id}: {v.question}")
