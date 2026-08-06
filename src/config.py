import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv
from langchain_core.language_models import BaseChatModel
from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver

# Load .env BEFORE any env-dependent code runs
load_dotenv()


def _create_llm() -> BaseChatModel:
    """Create LLM based on LLM_PROVIDER env var.

    Supported providers:
      deepseek  — ChatDeepSeek (default)
      ollama    — ChatOllama via localhost:11434
    """
    provider = os.environ.get("LLM_PROVIDER", "ollama").strip().lower()

    if provider == "deepseek":
        from langchain_deepseek import ChatDeepSeek

        return ChatDeepSeek(
            model=os.environ.get("LLM_MODEL", "deepseek-chat"),
            temperature=float(os.environ.get("LLM_TEMPERATURE", "0.3")),
            extra_body={"thinking": {"type": "disabled"}},
        )

    # default: ollama
    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=os.environ.get("LLM_MODEL", "deepseek-v4-flash:cloud"),
        temperature=float(os.environ.get("LLM_TEMPERATURE", "0.3")),
        base_url=os.environ.get("OLLAMA_BASE_URL", "http://localhost:11434"),
    )


LLM_INSTANCE = _create_llm()

# --- Checkpointer ---
conn = sqlite3.connect("checkpoints.db", check_same_thread=False)
MEMORY = SqliteSaver(conn)
MEMORY.serde = JsonPlusSerializer(
    allowed_msgpack_modules=[
        ("schemas", "InitialRecognition"),
        ("schemas", "IntentPresentation"),
        ("schemas", "ApprovedIntent"),
        ("schemas", "GoalUnit"),
    ]
)
RUNN_CONF: RunnableConfig = {"configurable": {"thread_id": "dev-session-1"}}
