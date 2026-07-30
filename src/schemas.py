"""definition of structures"""

from enum import StrEnum
from typing import Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# Pydantic schemas — First Intent Recognition
# ---------------------------------------------------------------------------


class InitialRecognition(BaseModel):
    """A preliminary assessment of what the user wants to achieve, what the primary and secondary goals are, and what additional information should be gathered"""

    main_goal: str = Field(
        description="The user's ultimate goal. The field should contain exactly one complete sentence that directly reflects the user's intent as expressed in the query."
    )
    goals: list[str] = Field(
        description="Each goals that user must understand and do in order to achieve the main goal, include whole goals here.  "
    )
    context: list[str] = Field(
        description="Interpretive conditions that narrow the scope of how the goal is understood. For example, if a user suggests indirect means of achieving a goal or expresses preferences in a query, these can be classified as interpretive conditions"
    )
    intent_frame: str = Field(
        description="""\
                              What kind of research does the user expect?
                              Extract intent_frame as a concise description of the task frame:
                              what kind of task this is, how the main goal and intermediate goals relate,
                              and what role the context plays.
                              """
    )


class IntentPresentation(BaseModel):
    """Providing the user with an understanding of the structure and the user's intent, as well as supporting the correction function via the InitialRecognition structure patch"""

    understanding: str = Field(
        description="How the model understands the user's request — in natural language, "
        "inferring from all fields of the recognition structure. "
        "Should read like: 'I understand that you want to...' "
        "Must not simply restate fields — synthesize them into a coherent picture."
    )


class IntentPatch(BaseModel):
    """A copy of the InitialRecognition structure that allows specific fields to be corrected after the user has provided further details"""

    main_goal: str | None = Field(
        default=None,
        description="The user's ultimate goal. The field should contain exactly one complete sentence that directly reflects the user's intent as expressed in the query.",
    )
    goals: list[str] | None = Field(
        default=None,
        description="Each goals that user must understand and do in order to achieve the main goal, include whole goals here.  ",
    )
    context: list[str] | None = Field(
        default=None,
        description="Interpretive conditions that narrow the scope of how the goal is understood. For example, if a user suggests indirect means of achieving a goal or expresses preferences in a query, these can be classified as interpretive conditions",
    )
    intent_frame: str | None = Field(
        default=None,
        description="""\
                              What kind of research does the user expect?
                              Extract intent_frame as a concise description of the task frame:
                              what kind of task this is, how the main goal and intermediate goals relate,
                              and what role the context plays.
                              """,
    )


class FeedbackEntry(BaseModel):
    kind: Literal["edit", "reinterpret"]
    content: str


# ---------------------------------------------------------------------------
# PLANING SCHEMAS
# ---------------------------------------------------------------------------


class GoalStatus(StrEnum):
    PENDING = "pending"
    IN_PROGRESS = ("in_progress",)
    DONE = "done"
    BLOCKED = "blocked"


class GoalUnit(BaseModel):
    goal_id: str
    kind: Literal["main", "intermediate"]
    statement: str
    role_in_user_goal: str
    success_condition: str

    depends_on: list[str] = Field(default_factory=list)
    related_context: list[str] = []
    unresolved_aspects: list[str] = []


class ApprovedIntent(BaseModel):
    original_utterance: str
    initial_recognition: InitialRecognition
    iterations: int
    feedback_history: list[FeedbackEntry]
    goals_units: list[GoalUnit]


# ---------------------------------------------------------------------------
#  Research Schemas
# ---------------------------------------------------------------------------
