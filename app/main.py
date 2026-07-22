# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth_router, hcp_router, interaction_router, agent_router
import app.models  # noqa: F401

app = FastAPI(title="HCP Log Interaction CRM", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # the Vite dev server origin
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router.router)
app.include_router(hcp_router.router)
app.include_router(interaction_router.router)
app.include_router(agent_router.router)


@app.get("/health")
def health_check():
    return {"status": "ok"}