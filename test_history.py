# test_history.py — temporary manual test

from app.core.database import SessionLocal
from app.agent.nodes.get_interaction_history import make_get_interaction_history_node

db = SessionLocal()
node = make_get_interaction_history_node(db)

result = node({"hcp_id": "d4b3aa5a-e0da-4841-acd0-66d06b6805dd"})  # use your real Cardiology Sharma id
print(result)

db.close()