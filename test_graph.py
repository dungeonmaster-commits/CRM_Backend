# test_graph.py — temporary manual test, safe to delete later

from app.core.database import SessionLocal
from app.agent.graph import build_graph

db = SessionLocal()
graph = build_graph(db)
config = {"configurable": {"thread_id": "test-thread-2"}}

result = graph.invoke(
    {"user_message": "I met Dr. Sharma today, discussed Cardivas, he seemed positive, gave him samples, will follow up next month"},
    config=config,
)
print(result)
db.close()