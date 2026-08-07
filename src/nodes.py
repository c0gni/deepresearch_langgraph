from typing import Literal, cast
from uuid import uuid4

from langchain_classic.prompts import ChatPromptTemplate
from langgraph.graph import END
from langgraph.types import Command, interrupt

from .config import LLM_INSTANCE
from .prompts import (
    GENERATE_GOALS_PROMPT,
    INTENT_PROMPT,
    PRESENT_ASSUMPTIONS_PROMPT,
    REFINE_INTENT_PROMPT,
)
from .schemas import (
    ApprovedIntent,
    GoalRoleInUserGoal,
    GoalsOutput,
    GoalUnit,
    InitialRecognition,
    IntentPatch,
    IntentPresentation,
)
from .state import AgentGraph
from .utils.prompts_view import show_markup, show_prompt


def extract_intent(state: AgentGraph) -> dict:
    """Stage 1: extract structured user intent from raw query."""
    messages = INTENT_PROMPT.format_messages(user_query=state["user_utterance"])
    intent = cast(
        "InitialRecognition",
        LLM_INSTANCE.with_structured_output(InitialRecognition).invoke(messages),
    )
    return {"intent": intent}


def generate_goals(state: AgentGraph) -> dict:
    intent = state["intent"]

    messages = GENERATE_GOALS_PROMPT.format_messages(
        user_query=state["user_utterance"],
        main_goal=intent.main_goal,
        context=intent.context,
        intent_frame=intent.intent_frame,
    )
    goals = cast("GoalsOutput", LLM_INSTANCE.with_structured_output(GoalsOutput).invoke(messages))

    return {"goals": goals.goals}


# ======= PRESENT WHAT AGENT UNDERSTOOD ========
def present_intent(state: AgentGraph) -> dict:
    """Stage 2: present interpretation of intent and structure to user"""
    intent = state["intent"]
    goals = state["goals"]
    messages = PRESENT_ASSUMPTIONS_PROMPT.format_messages(
        user_query=state["user_utterance"],
        main_goal=intent.main_goal,
        goals=goals,
        context="\n".join(f"- {c}" for c in intent.context),
        intent_frame=intent.intent_frame,
    )
    result = cast(
        "IntentPresentation",
        LLM_INSTANCE.with_structured_output(IntentPresentation).invoke(messages),
    )

    recognition_text = (
        f"[bold cyan]Main goal:[/bold cyan] {intent.main_goal}\n\n"
        "[bold cyan]Context:[/bold cyan]\n" + "\n".join(f"  • {c}" for c in intent.context) + "\n\n"
        f"[bold cyan]Intent frame:[/bold cyan] {intent.intent_frame}"
    )

    show_prompt(result.understanding, title="Presentation")
    show_markup(recognition_text, "Initial Recognition Structure")

    return {"presentation": result}


def refine_intent(state: AgentGraph) -> dict:
    intent = state["intent"]
    goals = state["goals"]
    presentation = state["presentation"]

    messages = REFINE_INTENT_PROMPT.format_messages(
        understanding=presentation.understanding,
        main_goal=intent.main_goal,
        intermediate_goals="\n".join(f"- {g}" for g in goals),
        context="\n".join(f"- {c}" for c in intent.context),
        intent_frame=intent.intent_frame,
        user_feedback=state.get("user_feedback", ""),
    )
    patch = cast("IntentPatch", LLM_INSTANCE.with_structured_output(IntentPatch).invoke(messages))
    refined = InitialRecognition(**{**intent.model_dump(), **patch.model_dump(exclude_none=True)})
    return {"intent": refined}


# ======================= PREPLANING STAGE ========================


# ---------------------------------------------------------------------------
# The most important function in Initial Recognition
# ---------------------------------------------------------------------------
def route_review(
    state: AgentGraph,
) -> Command[Literal["refine_intent", "extract_intent", END]]:
    decision = interrupt("Accept interpretation? [a/e/n]")

    if decision.strip().lower() == "a":
        intent = InitialRecognition.model_validate(state["intent"])
        goals = state["goals"]
        goals_units = [
            GoalUnit(
                goal_id=f"G{i}",
                statement=intent.main_goal if i == 0 else g,
                role_in_user_goal="",
            )
            for i, g in enumerate([intent.main_goal, *goals])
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
        feedback = interrupt("What do you want to change?")
        return Command(goto="refine_intent", update={"user_feedback": feedback})

    elif decision.strip().lower() == "n":
        hint = interrupt(
            "Describe what to clarify so the model can reinterpret from scratch (Enter to skip)"
        )
        new_utterance = f"{state['user_utterance']}\n\nAdditional clarification: {hint}"
        return Command(goto="extract_intent", update={"user_utterance": new_utterance})

    else:
        return Command(goto=END)


def brief_contruct(state: AgentGraph, recognized_intent) -> dict:
    d = {}

    return d


def _goals_output_2_goals_units(state: AgentGraph) -> list[GoalUnit]:
    goals = state["goals"]
    intent = state["intent"]
    structured_llm = LLM_INSTANCE.with_structured_output(GoalRoleInUserGoal)
    prompt = ChatPromptTemplate.from_template("""
            <task>
            Explain role of this intermediate goal in achieving the main goal.
            </task>
            <context>
            main_goal = {main_goal}
            intermediate_goal = {goal}
            </context>
            """)

    chain = prompt | structured_llm
    goals_units = []
    for goal in goals:
        result = cast(
            "GoalRoleInUserGoal", chain.invoke({"main_goal": intent.main_goal, "goal": goal})
        )
        goals_unit = GoalUnit(
            goal_id=str(uuid4()), statement=goal, role_in_user_goal=result.role_in_user_goal
        )
        goals_units.append(goals_unit)
    return goals_units
