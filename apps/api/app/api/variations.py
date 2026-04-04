import uuid
import os
import asyncio
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from PIL import Image, ImageEnhance
import colorsys

from app.database import get_db, async_session
from app.config import get_settings
from app.models.design import Design, DesignVariation
from app.schemas.design import ColorSwapRequest, MaterialSwapRequest, PrintPlacementRequest, BatchVariationRequest
from app.schemas.common import APIResponse, JobResponse
from app.middleware.auth import get_current_user, CurrentUser
from app.middleware.error_handler import NotFoundError
from app.services.job_store import create_job, update_job

router = APIRouter()
settings = get_settings()


def hex_to_hue(hex_color: str) -> float:
    hex_color = hex_color.lstrip("#")
    r, g, b = tuple(int(hex_color[i:i+2], 16) / 255.0 for i in (0, 2, 4))
    h, _, _ = colorsys.rgb_to_hsv(r, g, b)
    return h


async def _create_color_variation(design_id: str, color_hex: str, job_id: str):
    update_job(job_id, status="processing", progress=20, step="Applying color swap")
    await asyncio.sleep(0.5)

    async with async_session() as db:
        result = await db.execute(select(Design).where(Design.design_id == uuid.UUID(design_id)))
        design = result.scalar_one_or_none()
        if not design or not design.render_url:
            update_job(job_id, status="failed", error="No render available")
            return

        render_path = os.path.join(settings.storage_local_path, design.render_url)
        try:
            img = Image.open(render_path).convert("RGB")
        except Exception:
            img = Image.new("RGB", (512, 512), (200, 200, 200))

        # Mock color swap: tint the image
        r_tint = int(color_hex[1:3], 16)
        g_tint = int(color_hex[3:5], 16)
        b_tint = int(color_hex[5:7], 16)
        tint = Image.new("RGB", img.size, (r_tint, g_tint, b_tint))
        img = Image.blend(img, tint, 0.3)

        var_id = uuid.uuid4()
        var_dir = os.path.join(settings.storage_local_path, "variations", design_id)
        os.makedirs(var_dir, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        filename = f"color_{ts}_{var_id.hex[:6]}.png"
        img.save(os.path.join(var_dir, filename), "PNG")

        var_url = f"variations/{design_id}/{filename}"
        variation = DesignVariation(
            variation_id=var_id,
            design_id=uuid.UUID(design_id),
            variation_type="color_swap",
            variation_render_url=var_url,
            variation_attributes={"color_hex": color_hex},
        )
        db.add(variation)
        await db.commit()

        update_job(job_id, status="completed", progress=100, result={
            "variations": [{"variation_id": str(var_id), "variation_type": "color_swap", "render_url": var_url}]
        })


@router.post("/{design_id}/variations/color_swap", response_model=APIResponse)
async def color_swap(
    design_id: uuid.UUID,
    body: ColorSwapRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Design).where(Design.design_id == design_id))
    design = result.scalar_one_or_none()
    if not design:
        raise NotFoundError("Design", str(design_id))

    job_id = create_job("variation")
    background_tasks.add_task(_create_color_variation, str(design_id), body.new_color_hex, job_id)
    return APIResponse(data=JobResponse(job_id=job_id, estimated_duration_seconds=3))


@router.post("/{design_id}/variations/material_swap", response_model=APIResponse)
async def material_swap(
    design_id: uuid.UUID,
    body: MaterialSwapRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Design).where(Design.design_id == design_id))
    if not result.scalar_one_or_none():
        raise NotFoundError("Design", str(design_id))

    job_id = create_job("variation")

    async def _mock_material(did, mat, jid):
        update_job(jid, status="processing", progress=50, step=f"Applying {mat} texture")
        await asyncio.sleep(1)
        var_id = uuid.uuid4()
        async with async_session() as session:
            variation = DesignVariation(
                variation_id=var_id, design_id=uuid.UUID(did),
                variation_type="material_swap",
                variation_attributes={"material": mat},
            )
            session.add(variation)
            await session.commit()
        update_job(jid, status="completed", progress=100, result={
            "variations": [{"variation_id": str(var_id), "variation_type": "material_swap"}]
        })

    background_tasks.add_task(_mock_material, str(design_id), body.material, job_id)
    return APIResponse(data=JobResponse(job_id=job_id, estimated_duration_seconds=3))


@router.post("/{design_id}/variations/apply_print", response_model=APIResponse)
async def apply_print(
    design_id: uuid.UUID,
    body: PrintPlacementRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Design).where(Design.design_id == design_id))
    if not result.scalar_one_or_none():
        raise NotFoundError("Design", str(design_id))

    job_id = create_job("variation")

    async def _mock_print(did, zone, jid):
        update_job(jid, status="processing", progress=50, step=f"Placing print on {zone}")
        await asyncio.sleep(1)
        var_id = uuid.uuid4()
        async with async_session() as session:
            variation = DesignVariation(
                variation_id=var_id, design_id=uuid.UUID(did),
                variation_type="print",
                variation_attributes={"placement_zone": zone},
            )
            session.add(variation)
            await session.commit()
        update_job(jid, status="completed", progress=100, result={
            "variations": [{"variation_id": str(var_id), "variation_type": "print"}]
        })

    background_tasks.add_task(_mock_print, str(design_id), body.placement_zone, job_id)
    return APIResponse(data=JobResponse(job_id=job_id, estimated_duration_seconds=3))


@router.post("/{design_id}/variations/batch", response_model=APIResponse)
async def batch_variations(
    design_id: uuid.UUID,
    body: BatchVariationRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Design).where(Design.design_id == design_id))
    if not result.scalar_one_or_none():
        raise NotFoundError("Design", str(design_id))

    job_id = create_job("batch")

    async def _batch(did, colors, materials, jid):
        update_job(jid, status="processing", progress=10)
        variations = []
        total = len(colors or []) + len(materials or [])
        done = 0
        async with async_session() as session:
            for c in (colors or []):
                var_id = uuid.uuid4()
                v = DesignVariation(variation_id=var_id, design_id=uuid.UUID(did),
                                    variation_type="color_swap", variation_attributes={"color_hex": c})
                session.add(v)
                variations.append({"variation_id": str(var_id), "type": "color_swap", "color": c})
                done += 1
                update_job(jid, progress=int(done / max(total, 1) * 90))
                await asyncio.sleep(0.2)
            for m in (materials or []):
                var_id = uuid.uuid4()
                v = DesignVariation(variation_id=var_id, design_id=uuid.UUID(did),
                                    variation_type="material_swap", variation_attributes={"material": m})
                session.add(v)
                variations.append({"variation_id": str(var_id), "type": "material_swap", "material": m})
                done += 1
                update_job(jid, progress=int(done / max(total, 1) * 90))
                await asyncio.sleep(0.2)
            await session.commit()
        update_job(jid, status="completed", progress=100, result={"variations": variations})

    background_tasks.add_task(_batch, str(design_id), body.colors, body.materials, job_id)
    return APIResponse(data=JobResponse(job_id=job_id, estimated_duration_seconds=10))
