
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.api.routes.repositories import router as repositories_router
from app.api.routes.tasks import router as tasks_router

app = FastAPI(
    title=settings.APP_NAME,
    description="AI-powered automated software task generation platform",
    version=settings.APP_VERSION,
    debug=settings.DEBUG,
)

app.include_router(
    repositories_router,
    prefix=settings.API_PREFIX,
)

app.include_router(
    tasks_router,
    prefix=settings.API_PREFIX,
)

# Allow Flutter Web frontend to connect
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to CodeTask AI",
        "status": "running",
        "version": "1.0.0",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "CodeTask AI",
    }
