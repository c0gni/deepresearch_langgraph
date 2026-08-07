"""definition of structures"""

from enum import StrEnum
from typing import Literal
from uuid import uuid4

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Pydantic schemas — First Intent Recognition
# ---------------------------------------------------------------------------


class InitialRecognition(BaseModel):
    """Structured extraction of user intent from a research query."""

    main_goal: str = Field(
        description="The user's ultimate goal as exactly one complete sentence. "
        "Do NOT infer or add knowledge beyond what is literally stated."
    )
    context: list[str] = Field(
        default_factory=list,
        description="Interpretive conditions narrowing how the goal is understood. "
        "Examples: language preference, constraints, indirect means. "
        "Extract only what is literally stated in the query.",
    )
    intent_frame: str = Field(
        description="Research type: comparison, technical deep-dive, how-to guide, "
        "exploratory survey, or other. Explains how main goal and context relate."
    )


class IntentPresentation(BaseModel):
    """Natural-language synthesis of recognized intent for human review."""

    understanding: str = Field(
        description="How the model understands the request in natural language. "
        "Synthesize all recognition fields into one coherent description. "
        "Start with: 'I understand that you want to...' "
        "Do NOT restate fields separately — weave them together."
    )


# ---------------------------------------------------------------------------
# GOALS SCHEMA AND HELPERS SCHEMAS
# ---------------------------------------------------------------------------


class GoalsOutput(BaseModel):
    """Intermediate research goals generated from query and initial recognition."""

    goals: list[str] = Field(
        description="Intermediate goals the user must achieve to reach the main goal. "
        "Each goal is one concrete sentence stating what to research, understand, or do. "
        "Ordered logically: understanding → analysis → application. "
    )


class GoalStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    DONE = "done"
    BLOCKED = "blocked"


class GoalRoleInUserGoal(BaseModel):
    role_in_user_goal: str = Field(
        description="Strict role description in relation to the main goal"
    )


class GoalUnit(BaseModel):
    goal_id: str
    statement: str
    role_in_user_goal: str


# ---------------------------------------------------------------------------


class IntentPatch(BaseModel):
    """Partial recognition update (all fields Optional)."""

    main_goal: str | None = Field(
        default=None,
        description=InitialRecognition.model_fields["main_goal"].description,
    )
    context: list[str] | None = Field(
        default=None, description=InitialRecognition.model_fields["context"].description
    )
    intent_frame: str | None = Field(
        default=None, description=InitialRecognition.model_fields["intent_frame"].description
    )
    goals: list[str] | None = Field(
        default=None, description=GoalsOutput.model_fields["goals"].description
    )


class FeedbackEntry(BaseModel):
    kind: Literal["edit", "reinterpret"]
    content: str


# exact declaration to abiod bug has no member

# ---------------------------------------------------------------------------
# PLANING SCHEMAS
# ---------------------------------------------------------------------------


class ApprovedIntent(BaseModel):
    original_utterance: str
    initial_recognition: InitialRecognition
    iterations: int
    feedback_history: list[FeedbackEntry]
    goals_units: list[GoalUnit]


# ---------------------------------------------------------------------------
#  Research Schemas
# ---------------------------------------------------------------------------
