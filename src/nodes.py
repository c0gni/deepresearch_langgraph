from typing import Literal, cast

from langgraph.graph import END
from langgraph.types import Command, interrupt

from .config import LLM_AG
from .prompts import INTENT_PROMPT, PRESENT_ASSUMPTIONS_PROMPT, REFINE_INTENT_PROMPT
from .schemas import ApprovedIntent, GoalUnit, InitialRecognition, IntentPatch, IntentPresentation
from .state import AgentGraph
from .utils.prompts_view import show_markup, show_prompt


def extract_intent(state: AgentGraph) -> dict:
    """Stage 1: extract structured user intent from raw query."""
    messages = INTENT_PROMPT.format_messages(user_query=state["user_utterance"])
    intent = cast(
        "InitialRecognition",
        LLM_AG.with_structured_output(InitialRecognition).invoke(messages),
    )
    return {"intent": intent}


# =======PRESENT_WHAT_AGENT_UNDERSTOOD================
def present_intent(state: AgentGraph) -> dict:
    """Stage 2: present interpretation of intent and structure to user"""
    intent = state["intent"]
    messages = PRESENT_ASSUMPTIONS_PROMPT.format_messages(
        user_query=state["user_utterance"],
        main_goal=intent.main_goal,
        intermediate_goals="\n".join(f"- {g}" for g in intent.goals),
        context="\n".join(f"- {c}" for c in intent.context),
        intent_frame=intent.intent_frame,
    )
    result = cast(
        "IntentPresentation",
        LLM_AG.with_structured_output(IntentPresentation).invoke(messages),
    )

    recognition_text = (
        f"[bold cyan]Główny cel:[/bold cyan] {intent.main_goal}\n\n"
        f"[bold cyan]Poboczne cele:[/bold cyan]\n"
        + "\n".join(f"  • {g}" for g in intent.goals)
        + "\n\n"
        "[bold cyan]Kontekst:[/bold cyan]\n"
        + "\n".join(f"  • {c}" for c in intent.context)
        + "\n\n"
        f"[bold cyan]Forma:[/bold cyan] {intent.intent_frame}"
    )

    show_prompt(result.understanding, title="Presentation")
    show_markup(recognition_text, "Initial Recognition Structure")

    return {"presentation": result}


def refine_intent(state: AgentGraph) -> dict:
    print("DEBUG user_feedback:", state.get("user_feedback"))
    print("DEBUG full state keys: \n\n\n", list(state.keys()))
    intent = state["intent"]
    presentation = state["presentation"]
    messages = REFINE_INTENT_PROMPT.format_messages(
        understanding=presentation.understanding,
        main_goal=intent.main_goal,
        intermediate_goals="\n".join(f"- {g}" for g in intent.goals),
        context="\n".join(f"- {c}" for c in intent.context),
        intent_frame=intent.intent_frame,
        user_feedback=state.get("user_feedback", ""),
    )
    patch = cast("IntentPatch", LLM_AG.with_structured_output(IntentPatch).invoke(messages))
    refined = InitialRecognition(**{**intent.model_dump(), **patch.model_dump(exclude_none=True)})
    return {"intent": refined}


# ======================= PREPLANING STAGE ========================


# ---------------------------------------------------------------------------
# The most important function in Initial Recognition
# ---------------------------------------------------------------------------
def route_review(
    state: AgentGraph,
) -> Command[Literal["refine_intent", "extract_intent", END]]:
    decision = interrupt("Zaakceptować interpretacje? [a/e/n]")

    if decision.strip().lower() == "a":
        intent = state["intent"]
        goals_units = [
            GoalUnit(
                goal_id=f"G{i}",
                kind="main" if i == 0 else "intermediate",
                statement=intent.main_goal if i == 0 else g,
                role_in_user_goal="",
                success_condition="",
            )
            for i, g in enumerate([intent.main_goal, *intent.goals])
        ]
        approved = ApprovedIntent(
            original_utterance=state["user_utterance"],
            initial_recognition=intent,
            iterations=0,
            feedback_history=[],
            goals_units=goals_units,
        )
        return Command(goto="plan_research", update={"approved_intent": approved})

    elif decision.strip().lower() == "e":
        feedback = interrupt("Co chcesz zmienić?")
        return Command(goto="refine_intent", update={"user_feedback": feedback})

    elif decision.strip().lower() == "n":
        hint = interrupt(
            "Wypisz uwagi co do intepretacji, aby model lepiej zintepretował zapytranie od nowa (Enter aby pominąć)"
        )
        new_utterance = f"{state['user_utterance']}\n\nDodatkowe doprecyzowanie: {hint}"
        return Command(goto="extract_intent", update={"user_utterance": new_utterance})

    else:
        return Command(goto=END)


def brief_contruct(state: AgentGraph, recognized_intent) -> dict:
    d = {}

    return d
