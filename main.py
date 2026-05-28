import subprocess
from typing import cast
from typing_extensions import TypedDict, NotRequired, Literal
from dotenv import load_dotenv
from langgraph.graph import StateGraph, START, END
from langgraph.types import interrupt, Command
from langgraph.checkpoint.memory import MemorySaver
from langchain_core.runnables import RunnableConfig 
from langchain_deepseek import ChatDeepSeek
from prompts import (
    INTENT_PROMPT, 
    PRESENT_ASSUMPTIONS_PROMPT,
    QUERY_TB303, 
    REFINE_INTENT_PROMPT
)
from schemas import (
    InitialRecognition,
    IntentPresentation
)

load_dotenv()

memory = MemorySaver()
config: RunnableConfig = {"configurable": {"thread_id" : "dev-session-1"}}

llm = ChatDeepSeek(model="deepseek-v4-flash",
                   temperature=0.3,
                   extra_body={
                   "thinking":
                  {"type": "disabled",
                  },
               
    },)


# ---------------------------------------------------------------------------
# State
# ---------------------------------------------------------------------------

class AgentState(TypedDict):
    user_utterance: str
    intent: NotRequired[InitialRecognition]
    presentation: NotRequired[IntentPresentation]
    
    # preplaning
    user_feeback: NotRequired[str]
    


# ---------------------------------------------------------------------------
# Nodes LLM
# ---------------------------------------------------------------------------

def extract_intent(state: AgentState) -> dict:
    """Stage 1: extract structured user intent from raw query."""
    messages = INTENT_PROMPT.format_messages(user_query=state["user_utterance"])
    intent = cast(InitialRecognition, llm.with_structured_output(InitialRecognition).invoke(messages))
    return {"intent": intent}

def present_intent(state:AgentState) -> dict:
    """Stage 2: present interpretation of intent and structure to user"""
    intent = cast(InitialRecognition, state.get("intent"))
    messages= PRESENT_ASSUMPTIONS_PROMPT.format_messages(
        user_query=state["user_utterance"],
        main_goal =intent.main_goal,
        intermediate_goals="\n".join(f"- {g}" for g in intent.intermediate_goals),
        context="\n".join(f"- {c}" for c in intent.context),
        intent_frame=intent.intent_frame,

    )
    result = cast(IntentPresentation, llm.with_structured_output(IntentPresentation).invoke(messages))
    
    print("\n====Presentation====")
    print(result.understanding)
    print("\n====EXPAND_QUERY====")
    print(f"\n{result.expanded_query}\n")    
    
    return{"presentation" : result}

def refine_intent(state: AgentState) -> dict:
    intent = cast(InitialRecognition, state.get("intent"))
    presentation = cast(IntentPresentation, state.get("presentation"))
    messages = REFINE_INTENT_PROMPT.format_messages(
        understanding = presentation.understanding,
        main_goal=intent.main_goal,
        intermediate_goals="\n".join(f"- {g}" for g in intent.intermediate_goals),
        context ="\n".join(f"- {c}" for c in intent.context),
        intent_freame = intent.intent_frame, 
        user_feeback = state.get("user_feeback", ""),

    )
    refined = cast(InitialRecognition, llm.with_structured_output(InitialRecognition).invoke(messages))
    return {"intent": refined}
# ---------------------------------------------------------------------------
# Nodes orchestration
# ---------------------------------------------------------------------------
def route_review(state:AgentState) -> Command[Literal["refine_intent","extract_intent", END]]:
    decision = interrupt("Zaakceptować interpretacje? [a/e/n]")

    if decision.strip().lower() == "a":
        return Command(goto=END)
    elif decision.strip().lower() == "e":
        feedback = interrupt("Co chcesz zmienić?")
        return Command(goto='refine_intent', update= {"user_feedback":feedback})
    elif decision.strip().lower() == "n":
        hint = interrupt("Wypisz uwagi co do intepretacji, aby model lepiej zintepretował zapytranie od nowa (Enter aby pominąć)")
        new_utterance = f"{state['user_utterance']}\n\nDodatkowe doprecyzowanie: {hint}"
        return Command(goto='extract_intent', update={"user_utterance": new_utterance})
    else:
        return Command(goto=END)

# ---------------------------------------------------------------------------
# Graph
# ---------------------------------------------------------------------------

builder = StateGraph(AgentState)  # type: ignore[arg-type]

builder.add_node("extract_intent", extract_intent)
builder.add_node("present_intent",present_intent )
builder.add_node("route_review", route_review)
builder.add_node("refine_intent", refine_intent)


builder.add_edge(START, "extract_intent")
builder.add_edge("extract_intent", "present_intent")
builder.add_edge("present_intent", "route_review")
builder.add_edge("refine_intent", "present_intent")


graph = builder.compile(checkpointer=memory)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":

    result = graph.invoke({"user_utterance": QUERY_TB303},config=config)
    while "__interrupt__" in result:
        prompt = result["__interrupt__"][0].value
        user_input = input(f"{prompt}: ")
        result = graph.invoke(Command(resume=user_input), config=config)
    print("\n===DONE===")

    g = graph.get_graph().draw_mermaid()

    proc = subprocess.run(
    ['mmdc','-i','-','-o','-','-e',"png"],
    input= g.encode(),
    capture_output=True
    )
    subprocess.run(['feh','-'], input=proc.stdout)

    intent = cast(InitialRecognition, result["intent"])
    presentation = cast(IntentPresentation, result["presentation"])
    print(f"{'\n'*2}=== INTENT ===\n")
    print(f"Cel główny: {intent.main_goal}")
    print(f"Cele poboczne: {intent.intermediate_goals}")
    print(f"Kontekst: {intent.context}")
    print(f"Forma: {intent.intent_frame}")
    