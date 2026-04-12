# ── passlib 1.7.4 + bcrypt >= 4.0 compatibility patch ────────────────────────
# bcrypt 4.x raises ValueError for passwords > 72 bytes instead of silently
# truncating. passlib's detect_wrap_bug() deliberately passes a 128-byte test
# vector, which now crashes during backend initialization.
#
# Fix 1: patch bcrypt.hashpw to truncate at 72 bytes (restores old behavior).
# Fix 2: restore bcrypt.__about__ that passlib uses for version detection.
# Must run BEFORE any passlib import.
try:
    import types as _types
    import bcrypt as _bcrypt

    # Restore __about__ (removed in bcrypt 4.x)
    if not hasattr(_bcrypt, '__about__'):
        _about = _types.ModuleType('bcrypt.__about__')
        _about.__version__ = getattr(_bcrypt, '__version__', '4.0.0')
        _bcrypt.__about__ = _about

    # Wrap hashpw to silently truncate passwords > 72 bytes
    _orig_hashpw = _bcrypt.hashpw
    def _hashpw_patched(password: bytes, salt: bytes) -> bytes:
        if isinstance(password, (bytes, bytearray)) and len(password) > 72:
            password = password[:72]
        return _orig_hashpw(password, salt)
    _bcrypt.hashpw = _hashpw_patched

    # Wrap checkpw the same way
    _orig_checkpw = _bcrypt.checkpw
    def _checkpw_patched(password: bytes, hashed: bytes) -> bool:
        if isinstance(password, (bytes, bytearray)) and len(password) > 72:
            password = password[:72]
        return _orig_checkpw(password, hashed)
    _bcrypt.checkpw = _checkpw_patched
except Exception:
    pass
# ─────────────────────────────────────────────────────────────────────────────

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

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
