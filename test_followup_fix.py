# test_followup_fix.py

from app.core.database import SessionLocal
from app.agent.graph import build_graph
from langgraph.types import Command

db = SessionLocal()
graph = build_graph(db)
config = {"configurable": {"thread_id": "t-followup-retry"}}

result = graph.invoke({"user_message": "What follow-up should I do for Dr. Sharma?"}, config=config)
if "__interrupt__" in result:
    picked_id = result["__interrupt__"][0].value["candidates"][0]["id"]
    result = graph.invoke(Command(resume=picked_id), config=config)

print(result)
db.close()