"""FastAPI application entry point."""
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.db.connection import db_manager
from app.api.routes import health, analytics, credits, logs


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    print("Starting LLM Monitoring API...")
    yield
    # Shutdown
    print("Shutting down LLM Monitoring API...")
    await db_manager.close_all()


app = FastAPI(
    title="LLM Monitoring System API",
    description="Multi-environment LLM cost and usage monitoring dashboard backend",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(health.router, prefix=settings.api_prefix, tags=["Health"])
app.include_router(analytics.router, prefix=settings.api_prefix, tags=["Analytics"])
app.include_router(credits.router, prefix=settings.api_prefix, tags=["Credits"])
app.include_router(logs.router, prefix=settings.api_prefix, tags=["Logs"])


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "LLM Monitoring System API",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
    }
