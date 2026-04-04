import uuid
import os
import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from PIL import Image, ImageFilter, ImageEnhance
import io

from app.database import get_db
from app.config import get_settings
from app.models.design import Design
from app.schemas.design import RenderRequest
from app.schemas.common import APIResponse, JobResponse
from app.middleware.auth import get_current_user, CurrentUser
from app.middleware.error_handler import NotFoundError, ValidationError
from app.services.job_store import create_job, update_job

router = APIRouter()
settings = get_settings()


async def mock_render_task(design_id: str, job_id: str, prompt: str):
    """Mock render: applies artistic filters to sketch as placeholder for Stable Diffusion."""
    from app.database import async_session
    update_job(job_id, status="processing", progress=10, step="Loading sketch")
    await asyncio.sleep(1)

    async with async_session() as db:
        result = await db.execute(select(Design).where(Design.design_id == uuid.UUID(design_id)))
        design = result.scalar_one_or_none()
        if not design or not design.sketch_url:
            update_job(job_id, status="failed", error="Design or sketch not found")
            return

        update_job(job_id, progress=30, step="Processing sketch (mock diffusion)")
        await asyncio.sleep(1)

        sketch_path = os.path.join(settings.storage_local_path, design.sketch_url)
        try:
            img = Image.open(sketch_path)
        except Exception:
            # Create a placeholder if sketch file missing
            img = Image.new("RGB", (512, 512), (200, 180, 220))

        # Mock "render": apply stylistic filters
        img = img.filter(ImageFilter.SMOOTH_MORE)
        enhancer = ImageEnhance.Color(img)
        img = enhancer.enhance(1.5)
        enhancer = ImageEnhance.Contrast(img)
        img = enhancer.enhance(1.3)

        update_job(job_id, progress=70, step="Saving render")
        await asyncio.sleep(0.5)

        render_dir = os.path.join(settings.storage_local_path, "renders", design_id)
        os.makedirs(render_dir, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        render_filename = f"render_{ts}.png"
        render_path = os.path.join(render_dir, render_filename)
        img.save(render_path, "PNG")

        render_url = f"renders/{design_id}/{render_filename}"
        design.render_url = render_url
        design.render_generated_at = datetime.now(timezone.utc)
        design.status = "render_generated"
        await db.commit()

        update_job(job_id, status="completed", progress=100, step="Done", result={
            "design_id": design_id,
            "render_url": render_url,
            "model_version": "mock-v1.0",
        })


@router.post("/{design_id}/render", response_model=APIResponse)
async def generate_render(
    design_id: uuid.UUID,
    body: RenderRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Design).where(Design.design_id == design_id, Design.brand_id == current_user.brand_id)
    )
    design = result.scalar_one_or_none()
    if not design:
        raise NotFoundError("Design", str(design_id))

    job_id = create_job("render")
    background_tasks.add_task(mock_render_task, str(design_id), job_id, body.prompt)

    return APIResponse(
        data=JobResponse(
            job_id=job_id,
            status="queued",
            estimated_duration_seconds=5,
            polling_interval_seconds=1,
        )
    )
