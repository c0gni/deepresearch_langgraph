import sqlite3

from langchain_core.runnables import RunnableConfig
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.serde.jsonplus import JsonPlusSerializer
from langgraph.checkpoint.sqlite import SqliteSaver

LLM_AG = ChatDeepSeek(
    model="deepseek-chat",
    temperature=0.3,
    extra_body={"thinking": {"type": "disabled"}},
)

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
