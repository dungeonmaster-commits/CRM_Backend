# test_log_interaction.py — temporary manual test

from app.core.database import SessionLocal
from app.agent.graph import build_graph
from langgraph.types import Command

db = SessionLocal()
graph = build_graph(db)
config = {"configurable": {"thread_id": "test-thread-3"}}

# First call — pauses at disambiguation
result1 = graph.invoke(
    {"user_message": "I met Dr. Sharma today, discussed Cardivas, he seemed positive, gave him samples, will follow up next month"},
    config=config,
)
print("--- Paused ---")
print(result1)

# Resume, picking the Cardiology Sharma
picked_id = result1["__interrupt__"][0].value["candidates"][0]["id"]
result2 = graph.invoke(Command(resume=picked_id), config=config)
print("--- Final (after log_interaction) ---")
print(result2)

db.close()