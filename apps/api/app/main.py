from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

# Load .env into os.environ BEFORE any settings or provider code runs.
# pydantic-settings reads .env values into the model but does NOT populate
# os.environ — load_dotenv() fills that gap so os.getenv() works everywhere.
from dotenv import load_dotenv
load_dotenv(override=False)  # override=False keeps real env vars (Docker) intact

from app.config import get_settings
from app.api import auth, designs, render, variations, scoring, assets, custom_styles, collections, jobs, health, admin, providers
from app.middleware.error_handler import register_exception_handlers
from app.middleware.logging import RequestLoggingMiddleware

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    import os
    os.makedirs(settings.storage_local_path, exist_ok=True)
    os.makedirs(f"{settings.storage_local_path}/sketches", exist_ok=True)
    os.makedirs(f"{settings.storage_local_path}/renders", exist_ok=True)
    os.makedirs(f"{settings.storage_local_path}/variations", exist_ok=True)

    # Auto-configure AI model providers from environment variables
    from app.providers.registry import auto_configure_from_env
    await auto_configure_from_env()

    yield
    # Shutdown


app = FastAPI(
    title="Creative Commerce OS",
    description="Platform combining sketch-to-render with commercial intelligence",
    version="1.0.0",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.add_middleware(RequestLoggingMiddleware)

# Exception handlers
register_exception_handlers(app)

# Routes
app.include_router(health.router, tags=["Health"])
app.include_router(auth.router, prefix="/auth", tags=["Auth"])
app.include_router(designs.router, prefix="/api/v1/designs", tags=["Designs"])
app.include_router(render.router, prefix="/api/v1/designs", tags=["Render"])
app.include_router(variations.router, prefix="/api/v1/designs", tags=["Variations"])
app.include_router(scoring.router, prefix="/api/v1/designs", tags=["Scoring"])
app.include_router(assets.router, prefix="/api/v1/assets", tags=["Assets"])
app.include_router(custom_styles.router, prefix="/api/v1/custom_styles", tags=["Custom Styles"])
app.include_router(collections.router, prefix="/api/v1/collections", tags=["Collections"])
app.include_router(jobs.router, prefix="/api/v1/jobs", tags=["Jobs"])
app.include_router(admin.router, prefix="/api/v1/admin", tags=["Admin"])
app.include_router(providers.router, tags=["Providers"])

# Static Files
from fastapi.staticfiles import StaticFiles
app.mount("/uploads", StaticFiles(directory=settings.storage_local_path), name="uploads")
