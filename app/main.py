from fastapi import FastAPI
from app.core.config import settings
from app.api.jobs import router as jobs_router
from app.api.preferences import router as prefs_router
from app.api.tools import router as tools_router

app = FastAPI(
    title=settings.PROJECT_NAME,
    version="0.1.0",
)

app.include_router(jobs_router)
app.include_router(prefs_router)
app.include_router(tools_router)

@app.get("/")
async def root():
    return {"message": f"Welcome to {settings.PROJECT_NAME}", "status": "healthy"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
