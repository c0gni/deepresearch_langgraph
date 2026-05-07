# LangGraph Quickstart Reference

> Fetched from https://docs.langchain.com/oss/python/langgraph/quickstart — May 2026

## Install

```bash
# With uv (recommended)
uv init my-agent
cd my-agent
uv add langgraph langchain langchain-anthropic python-dotenv

# With pip
pip install -U langgraph langchain langchain-anthropic python-dotenv
```

## Minimal Hello-World (no tools)

```python
from langgraph.graph import StateGraph, MessagesState, START, END

def mock_llm(state: MessagesState):
    return {"messages": [{"role": "ai", "content": "hello world"}]}

graph = StateGraph(MessagesState)
graph.add_node(mock_llm)
graph.add_edge(START, "mock_llm")
graph.add_edge("mock_llm", END)
graph = graph.compile()

result = graph.invoke({"messages": [{"role": "user", "content": "hi!"}]})
```

## Full Tool-Calling Agent (Graph API)

### 1. Define tools and model
```python
from langchain_core.tools import tool
from langchain.chat_models import init_chat_model

model = init_chat_model("claude-sonnet-4-6", temperature=0)

@tool
def multiply(a: int, b: int) -> int:
    """Multiply a and b."""
    return a * b

tools = [multiply]
tools_by_name = {t.name: t for t in tools}
model_with_tools = model.bind_tools(tools)
```

### 2. Define state
```python
from typing import Annotated
import operator
from langchain_core.messages import AnyMessage
from typing_extensions import TypedDict

class MessagesState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
```

### 3. Define nodes
```python
from langchain_core.messages import SystemMessage, ToolMessage

def llm_call(state: MessagesState):
    return {
        "messages": [model_with_tools.invoke(
            [SystemMessage(content="You are helpful.")] + state["messages"]
        )]
    }

def tool_node(state: MessagesState):
    results = []
    for tc in state["messages"][-1].tool_calls:
        obs = tools_by_name[tc["name"]].invoke(tc["args"])
        results.append(ToolMessage(content=str(obs), tool_call_id=tc["id"]))
    return {"messages": results}
```

### 4. Build and compile
```python
from typing import Literal
from langgraph.graph import StateGraph, START, END

def should_continue(state: MessagesState) -> Literal["tool_node", "__end__"]:
    if state["messages"][-1].tool_calls:
        return "tool_node"
    return END

builder = StateGraph(MessagesState)
builder.add_node("llm_call", llm_call)
builder.add_node("tool_node", tool_node)
builder.add_edge(START, "llm_call")
builder.add_conditional_edges("llm_call", should_continue, ["tool_node", END])
builder.add_edge("tool_node", "llm_call")
graph = builder.compile()
```

### 5. Invoke
```python
from langchain_core.messages import HumanMessage
result = graph.invoke({"messages": [HumanMessage(content="Multiply 3 and 4")]})
```

## Application Structure (for LangSmith Deployment)

```
my-app/
├── src/
│   └── agent/
│       ├── __init__.py
│       ├── state.py       # TypedDict state
│       ├── tools.py       # @tool definitions
│       ├── nodes.py       # node functions
│       └── graph.py       # compiled graph variable
├── langgraph.json         # {"graphs": {"agent": "./src/agent/graph.py:graph"}}
├── pyproject.toml
└── .env
```

`langgraph.json` example:
```json
{
  "dependencies": ["."],
  "graphs": {
    "agent": "./src/agent/graph.py:graph"
  },
  "env": "./.env"
}
```

## Key Concepts

| Concept | Description |
|---------|-------------|
| `StateGraph` | Graph that flows typed state between nodes |
| `MessagesState` | Built-in state with `messages: list[AnyMessage]` |
| `START / END` | Sentinel nodes for graph entry/exit |
| `add_node` | Register a callable as a node |
| `add_edge` | Unconditional transition between nodes |
| `add_conditional_edges` | Routing function decides next node |
| `compile()` | Returns a `CompiledGraph` — runnable with `.invoke()` / `.stream()` |
| `MemorySaver` | In-memory checkpointer for persistence / human-in-the-loop |
| `interrupt()` | Pause graph mid-execution for human review |

## Adding Persistence (Checkpointing)

```python
from langgraph.checkpoint.memory import MemorySaver

checkpointer = MemorySaver()
graph = builder.compile(checkpointer=checkpointer)

config = {"configurable": {"thread_id": "session-1"}}
graph.invoke({"messages": [HumanMessage("hi")]}, config=config)
```

## Local Dev Server

```bash
uv add langgraph-cli
uv run langgraph dev   # hot-reload server + LangSmith Studio
```

## Key Documentation Links

- Overview: https://docs.langchain.com/oss/python/langgraph/overview
- Quickstart: https://docs.langchain.com/oss/python/langgraph/quickstart
- Graph API: https://docs.langchain.com/oss/python/langgraph/graph-api
- Functional API: https://docs.langchain.com/oss/python/langgraph/functional-api
- Persistence: https://docs.langchain.com/oss/python/langgraph/persistence
- Interrupts (Human-in-the-loop): https://docs.langchain.com/oss/python/langgraph/interrupts
- Streaming: https://docs.langchain.com/oss/python/langgraph/streaming
- Subgraphs: https://docs.langchain.com/oss/python/langgraph/use-subgraphs
- Durable Execution: https://docs.langchain.com/oss/python/langgraph/durable-execution
- Application Structure: https://docs.langchain.com/oss/python/langgraph/application-structure
- Deploy: https://docs.langchain.com/oss/python/langgraph/deploy
- LangSmith Tracing: https://docs.langchain.com/langsmith/trace-with-langgraph
- Python SDK reference: https://docs.langchain.com/oss/python/reference/langgraph-python
- Checkpointer integrations: https://docs.langchain.com/oss/python/integrations/checkpointers/index
