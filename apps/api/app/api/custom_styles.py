import uuid
import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.database import get_db, async_session
from app.models.custom_style import BrandCustomStyle
from app.schemas.common import APIResponse, JobResponse
from app.middleware.auth import get_current_user, require_role, CurrentUser
from app.middleware.error_handler import NotFoundError
from app.services.job_store import create_job, update_job

router = APIRouter()


@router.post("", response_model=APIResponse)
async def create_custom_style(
    brand_id: uuid.UUID,
    style_name: str,
    style_type: str = "moodboard",
    num_images: int = 20,
    background_tasks: BackgroundTasks = None,
    current_user: CurrentUser = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    style = BrandCustomStyle(
        brand_id=brand_id,
        style_name=style_name,
        style_type=style_type,
        training_images_count=num_images,
    )
    db.add(style)
    await db.flush()
    await db.refresh(style)

    job_id = create_job("lora")

    async def _mock_training(sid: str, jid: str):
        for pct in [10, 30, 50, 70, 90]:
            update_job(jid, status="processing", progress=pct, step=f"Training LoRA model ({pct}%)")
            await asyncio.sleep(1)
        async with async_session() as session:
            await session.execute(
                update(BrandCustomStyle)
                .where(BrandCustomStyle.style_id == uuid.UUID(sid))
                .values(trained_at=datetime.now(timezone.utc), model_version="lora-mock-v1.0")
            )
            await session.commit()
        update_job(jid, status="completed", progress=100, result={
            "style_id": sid, "status": "ready", "model_version": "lora-mock-v1.0"
        })

    background_tasks.add_task(_mock_training, str(style.style_id), job_id)

    return APIResponse(data={
        "style_id": str(style.style_id),
        "status": "training",
        "job_id": job_id,
    })


@router.get("/{style_id}", response_model=APIResponse)
async def get_custom_style(
    style_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(BrandCustomStyle).where(BrandCustomStyle.style_id == style_id))
    style = result.scalar_one_or_none()
    if not style:
        raise NotFoundError("CustomStyle", str(style_id))
    return APIResponse(data={
        "style_id": str(style.style_id),
        "brand_id": str(style.brand_id),
        "style_name": style.style_name,
        "style_type": style.style_type,
        "is_active": style.is_active,
        "trained_at": style.trained_at.isoformat() if style.trained_at else None,
        "model_version": style.model_version,
    })


@router.post("/{style_id}/activate", response_model=APIResponse)
async def activate_style(
    style_id: uuid.UUID,
    current_user: CurrentUser = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(BrandCustomStyle).where(BrandCustomStyle.style_id == style_id))
    style = result.scalar_one_or_none()
    if not style:
        raise NotFoundError("CustomStyle", str(style_id))

    # Deactivate other styles for this brand
    await db.execute(
        update(BrandCustomStyle)
        .where(BrandCustomStyle.brand_id == style.brand_id)
        .values(is_active=False)
    )

    style.is_active = True
    await db.flush()

    return APIResponse(data={"style_id": str(style_id), "is_active": True})
