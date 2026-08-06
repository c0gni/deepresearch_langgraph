from typing import NotRequired, TypedDict

from .schemas import ApprovedIntent, GoalUnit, InitialRecognition, IntentPresentation


class AgentGraph(TypedDict):
    # ========= STAGE 1 - Initial Intent Recognition ============
    user_utterance: str
    intent: NotRequired[InitialRecognition]
    goals: NotRequired[list[str]]
    presentation: NotRequired[IntentPresentation]
    # preplaning
    user_feedback: NotRequired[str]
    # ========= STAGE 2 - Tree of Tasks and Plans ============
    approved_intent: NotRequired[ApprovedIntent]
    goals_units: NotRequired[list[GoalUnit]]
