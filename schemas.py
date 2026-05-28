"""definition of structures"""
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Pydantic schemas — 
# ---------------------------------------------------------------------------

class InitialRecognition(BaseModel):
    """A preliminary assessment of what the user wants to achieve, what the primary and secondary goals are, and what additional information should be gathered"""
    main_goal: str = Field(description="The user's ultimate goal. The field should contain exactly one complete sentence that directly reflects the user's intent as expressed in the query.")
    intermediate_goals: list[str] = Field(description="Things the user must understand and do in order to achieve the goal. ")
    context: list[str] = Field(description="Interpretive conditions that narrow the scope of how the goal is understood. For example, if a user suggests indirect means of achieving a goal or expresses preferences in a query, these can be classified as interpretive conditions")
    intent_frame: str = Field(description="""\
                              What kind of research does the user expect?
                              Extract intent_frame as a concise description of the task frame:
                              what kind of task this is, how the main goal and intermediate goals relate,
                              and what role the context plays.
                              """)


class IntentPresentation(BaseModel):
    """Stage 2 output: model's interpretation and expanded query."""
    
    understanding: str = Field(
        description="How the model understands the user's request — in natural language, "
                    "inferring from all fields of the recognition structure. "
                    "Should read like: 'I understand that you want to...' "
                    "Must not simply restate fields — synthesize them into a coherent picture."
    )
    expanded_query: str = Field(
        description="An enriched, technically precise reformulation of the original query. "
                    "Incorporates the main goal, intermediate goals and context into one "
                    "comprehensive research request. More specific and actionable than the original."
    )