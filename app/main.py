from fastapi import FastAPI
from app.routers import auth_router,hcp_router, interaction_router
import app.models 

app=FastAPI(title="HCP LOG INTERACTION CRM", version="0.1.0")

app.include_router(auth_router.router)
app.include_router(hcp_router.router)
app.include_router(interaction_router.router)

@app.get("/health")
def health_check():
    return {"status":"ok"}

