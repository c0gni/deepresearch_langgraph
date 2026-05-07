# deepresearch_langgraph — Agent Instructions

This is a **LangGraph** project for building stateful AI agents and multi-agent workflows.

## Stack

| Tool | Purpose |
|------|---------|
| `uv` | Package manager — always use `uv add` / `uv run` |
| Python 3.13 | Runtime (pinned in `.python-version`) |
| LangGraph 1.x | Graph orchestration framework |
| LangChain 1.x | Model + tool integrations |
| LangSmith | Tracing, evaluation, deployment |

## Key Commands

```bash
uv add <package>            # install dependency
uv run python <script>      # run script in venv
uv run langgraph dev        # start local dev server with Studio UI
uv run pytest               # run tests
```

## Project Layout

```
src/agent/
├── state.py    # TypedDict state (Annotated + reducers)
├── tools.py    # @tool functions
├── nodes.py    # node functions (state → partial state dict)
└── graph.py    # compiled graph; exports `graph` used by langgraph.json
langgraph.json  # deployment config (graphs, deps, env)
.env.example    # env var template
```

## LangGraph Conventions

- State: `TypedDict` + `Annotated[list[AnyMessage], operator.add]` — never mutate in-place
- Nodes: pure functions returning a partial dict, injected deps via `functools.partial`
- Edges: use `END` constant (not string `"__end__"`) in conditional routers
- Compile: `builder.compile()` → exports as `graph` at module level
- Persistence: `builder.compile(checkpointer=MemorySaver())` for sessions
- Secrets: always `.env` + `python-dotenv`, never hard-coded

## MCP Integration

Future MCP servers will be added to this project. When integrating:
1. Load tools with `langchain_mcp_adapters` and pass to `model.bind_tools()`
2. Add `"mcp_servers"` key to `langgraph.json` for deployment
3. Document each MCP here under this section

Reference: https://docs.langchain.com/oss/python/langchain/mcp

## Key Documentation

- LangGraph Python overview: https://docs.langchain.com/oss/python/langgraph/overview
- Quickstart (local copy): [.github/agents/resources/langgraph-quickstart.md](.github/agents/resources/langgraph-quickstart.md)
- Application structure: https://docs.langchain.com/oss/python/langgraph/application-structure
- Persistence & checkpointers: https://docs.langchain.com/oss/python/langgraph/persistence
- Human-in-the-loop: https://docs.langchain.com/oss/python/langgraph/interrupts
- Streaming: https://docs.langchain.com/oss/python/langgraph/streaming
- LangSmith tracing: https://docs.langchain.com/langsmith/trace-with-langgraph

## Custom Agent

Use the **LangGraph Dev** agent (`.github/agents/langgraph-dev.agent.md`) for all LangGraph programming tasks — it knows project conventions, patterns, and when to fetch up-to-date docs.

## Environment

Copy `.env.example` → `.env` and fill in your API keys before running anything.
Set `LANGSMITH_TRACING=true` for debugging graphs.
