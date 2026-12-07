
"""FastAPI application entry point."""

from contextlib import asynccontextmanager, suppress
import asyncio

from app.workflows.worker import run_worker
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.core.config import settings
from app.core.database import init_db, close_db

from app.api.routes import (
    health,
    verify,
    jobs,
    reports,
    graph,
    auth,
    healing,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan - startup and shutdown."""

    await init_db()

    task = asyncio.create_task(run_worker())

    try:
        yield
    finally:
        task.cancel()

        with suppress(asyncio.CancelledError):
            await task

        await close_db()


app = FastAPI(
    title="TruthMesh API",
    description="Programmable verification gateway for AI-generated research",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs" if settings.app_env == "development" else None,
    redoc_url="/redoc" if settings.app_env == "development" else None,
)


# CORS middleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):

    from app.schemas.base import ErrorResponse, ErrorDetail
    import logging

    logging.exception("Unhandled exception")

    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error=ErrorDetail(
                code="INTERNAL_ERROR",
                message="An unexpected error occurred",
            )
        ).model_dump(),
    )


# Include existing routers

app.include_router(health.router)
app.include_router(verify.router)
app.include_router(jobs.router)
app.include_router(reports.router)
app.include_router(graph.router)
app.include_router(auth.router)


# V5 Self-Healing Router

app.include_router(healing.router)


@app.get("/")
async def root():
    """Root endpoint."""

    return {
        "name": "TruthMesh API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health",
    }
