## v0.4.1 (2026-08-14)

### Feat

- **main**: add debug and normal stream display modes via CLI arg
- **utils**: add show_graph_normal for non-debug stream mode
- **utils**: add depth control, chunk-type routing, and step counter to debug stream view
- **graph**: rich view with panels for chunks in stream graph

## v0.4.0 (2026-08-07)

### Feat

- **intent**: build ApprovedIntent with converted GoalUnit list
- **goals**: add goals to goal_unit list function
- **goals**: add pydantic structure GoalRoleInUserGoal structured output

### Fix

- **file_name**: fix extension of file

### Refactor

- **runtime-structures**: validate graph output into pydantic models
- **goals**: refactor GoalUnit useless fields delete

## v0.3.0 (2026-08-06)

### Feat

- **graph**: add generate_goals node between extract_intent and present_intent

### Refactor

- **data**: moved query from code to separate file
- **prompts**: English XML-structured prompts, add GENERATE_GOALS_PROMPT
- **config**: multi-provider LLM factory with ollama and deepseek
- **schemas**: separate goals from InitialRecognition add GoalsOutput
- **lang**: translate all code comments, UI strings, and config to English
- **config**: add markdownlint and Zenical documentation

## v0.2.0 (2026-07-30)

### BREAKING CHANGE

- main.py, prompts.py, schemas.py moved to src/ package.
Added config.py (LLM), state.py (AgentGraph TypedDict),
nodes.py (graph nodes), utils/prompts_view.py (Rich display).
- All app code moved from root to src/ package. Flat script imports no longer work.

### Feat

- add human-in-the-loop review loop with refine/reset intent

### Refactor

- move flat scripts into src/ package
