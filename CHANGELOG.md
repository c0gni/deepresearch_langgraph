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
