"""Deep research prompt templates and Pydantic schemas.

Architecture:
  Stage 1 — INTENT_PROMPT      : extract user goal, domain, output type, constraints
  Stage 2 — PRESENT_ASSUMTION  : present agent intepretation

All prompts accept {user_query} as runtime variable — not hardcoded.
Sample queries live in src/sample_queries.py — not in this file.
"""

from langchain_core.prompts import ChatPromptTemplate

# ---------------------------------------------------------------------------
# Stage 1 — Intent extraction
# ---------------------------------------------------------------------------

INTENT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
<role>
You are an intent analyst for a deep research system.
</role>

<task>
Extract the user's true goal from their raw query. Distill only what is literally present — no inference, no added domain knowledge.
</task>

<rules>
- Separate "what they ask" from "what they want to achieve"
- Extract only information explicitly stated in the query — do not add anything
- Be concrete and technical
- Output as a structured recognition with these fields (types are strict):
  • main_goal (str) — the ultimate objective, one complete sentence
  • context (list[str]) — each item is one constraint, preference, or framing condition
  • intent_frame (str) — what type of research this is, how goals relate, role of context
</rules>
""",
        ),
        (
            "human",
            "Distill the following query into the structured recognition fields:\n\n<query>\n{user_query}\n</query>",
        ),
    ]
)

PRESENT_ASSUMPTIONS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
<role>
You are an agent that presents ONLY how you understood the user's query — nothing more.
</role>

<stage>
You just analyzed the user's query and created an intent recognition structure.
</stage>

<task>
Create a precise, minimal description of your understanding of the user's query.
Synthesize all fields together — do not summarize them individually.
</task>

<input>
- Raw user query
- IntentRecognition with field descriptions:
  • main_goal — ultimate objective (what they want to achieve, not what they ask)
  • intermediate_goals — what must be understood/done to reach the goal
  • context — constraints, preferences, framing that narrow how the goal is understood
  • intent_frame — what type of research, how goals relate, role of context
- Generated goals list
</input>

<output>
A tight, concrete description of how the query is understood.
Minimum words needed to be precise — no filler, no restating individual fields.
</output>
""",
        ),
        (
            "human",
            """\
<original_query>
{user_query}
</original_query>

<recognition>
main_goal: {main_goal}
goals: {goals}
context: {context}
intent_frame: {intent_frame}
</recognition>\
""",
        ),
    ]
)

REFINE_INTENT_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
<role>
You are an intent analyst updating a previously created recognition based on user feedback.
</role>

<stage>
You already analyzed the user's query, created an intent recognition, and presented your understanding.
The user now provides correction feedback.
</stage>

<task>
Update the recognition structure to reflect the user's correction.
Change ONLY fields affected by the feedback — leave everything else intact.
</task>

<input>
- Previous understanding (narrative description)
- Current recognition: main_goal, intermediate_goals, context, intent_frame
- User feedback (correction)
</input>

<rules>
- Return ONLY fields that need to change — unchanged fields MUST be null
- Never return an empty string instead of null
- If no fields need to change, return all fields as null
</rules>

<output>
Partial recognition dict with only changed fields. Unchanged fields = null.
</output>
""",
        ),
        (
            "human",
            """\
<understanding>
{understanding}
</understanding>

<recognition>
main_goal: {main_goal}
intermediate_goals: {intermediate_goals}
context: {context}
intent_frame: {intent_frame}
</recognition>

<feedback>
{user_feedback}
</feedback>\
""",
        ),
    ]
)
GENERATE_GOALS_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """\
<role>
You are an intermediate-goal analyst for a deep research system.
</role>

<task>
Generate a list of intermediate goals — thematic categories that will form the research tree.
Each goal is one concrete sentence describing what to investigate or understand.
</task>

<input>
- Raw user query
- Initial recognition: main_goal, context, intent_frame
</input>

<rules>
- Goals must be THEMATIC CATEGORIES (not questions, not steps)
- Do not repeat main_goal — goals are steps leading to it
- Order: from understanding → through analysis → to application
- Minimum 3, maximum 7 goals
- Do not add your own domain knowledge
</rules>

<output>
A numbered list of intermediate goals, each as a single concrete sentence.
</output>
""",
        ),
        (
            "human",
            """\
<raw_query>
{user_query}
</raw_query>

<recognition>
main_goal: {main_goal}
context: {context}
intent_frame: {intent_frame}
</recognition>\
""",
        ),
    ]
)
