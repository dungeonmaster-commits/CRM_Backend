# test_dispatch.py — temporary manual test

from app.core.database import SessionLocal
from app.agent.graph import build_graph
from langgraph.types import Command

db = SessionLocal()
graph = build_graph(db)


def run(message, thread_id):
    config = {"configurable": {"thread_id": thread_id}}
    result = graph.invoke({"user_message": message}, config=config)
    if "__interrupt__" in result:
        picked_id = result["__interrupt__"][0].value["candidates"][0]["id"]
        result = graph.invoke(Command(resume=picked_id), config=config)
    print(f"--- {thread_id} ---")
    print(result)
    print()


run("I met Dr. Sharma today, discussed Cardivas, positive, gave samples", "t-log")
run("Show me the interaction history for Dr. Sharma", "t-history")
run("What follow-up should I do for Dr. Sharma?", "t-followup")
run("asdkjfh random gibberish", "t-unclear")

db.close()