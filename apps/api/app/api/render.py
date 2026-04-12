import uuid
import os
import asyncio
import httpx
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, BackgroundTasks
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.database import get_db
from app.config import get_settings
from app.models.design import Design
from app.schemas.design import RenderRequest
from app.schemas.common import APIResponse, JobResponse
from app.middleware.auth import get_current_user, CurrentUser
from app.middleware.error_handler import NotFoundError
from app.services.job_store import create_job, update_job

router = APIRouter()
settings = get_settings()


# ── Helpers ───────────────────────────────────────────────────────────────────

async def _download_image(url: str) -> bytes:
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.get(url)
        resp.raise_for_status()
        return resp.content


def _save_render(data: bytes, design_id: str) -> str:
    """Save raw image bytes and return the relative path."""
    render_dir = os.path.join(settings.storage_local_path, "renders", design_id)
    os.makedirs(render_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    path = os.path.join(render_dir, f"render_{ts}.png")
    with open(path, "wb") as f:
        f.write(data)
    return f"renders/{design_id}/{os.path.basename(path)}"


# ── Background tasks ──────────────────────────────────────────────────────────

async def _try_generate(
    registry,
    provider_id: str | None,
    prompt: str,
    job_id: str,
    reference_image_bytes: bytes | None = None,
) -> tuple[bytes | None, str | None]:
    """
    Try every configured image provider in order.
    Returns (image_bytes, provider_id_used) or (None, None) if all fail.
    preferred provider_id is tried first; failures silently fall through.

    When reference_image_bytes is supplied, the provider is asked to keep the
    person/outfit from the reference and only change the capture setup described
    in `prompt`.
    """
    from app.providers.base import ImageGenerationRequest

    req = ImageGenerationRequest(
        prompt=prompt,
        width=1024,
        height=1024,
        num_images=1,
        num_steps=30,
        reference_image_bytes=reference_image_bytes,
    )

    # Build ordered candidate list: preferred first, then the rest
    candidates = list(registry._image_providers.values())
    if provider_id:
        preferred = registry.get_image_provider(provider_id)
        if preferred:
            candidates = [preferred] + [p for p in candidates if p.provider_id != provider_id]

    for p in candidates:
        cfg = registry._configs.get(p.provider_id)
        if cfg and not cfg.is_enabled:
            continue
        try:
            if not await p.health_check():
                continue
        except Exception:
            continue

        update_job(job_id, progress=30, step=f"Gerando com {p.display_name}…")
        try:
            result = await p.generate_image(req)
            if result.success:
                if result.image_urls:
                    img_bytes = await _download_image(result.image_urls[0])
                elif result.image_data:
                    img_bytes = result.image_data[0]
                else:
                    continue
                return img_bytes, p.provider_id
            else:
                update_job(job_id, step=f"{p.display_name} falhou ({result.error}) — tentando próximo…")
        except Exception as e:
            update_job(job_id, step=f"{p.display_name} erro ({e}) — tentando próximo…")

    return None, None


async def ai_render_task(design_id: str, job_id: str, prompt: str, provider_id: str | None = None):
    """
    Attempts to render using a healthy image provider.
    When the design has a sketch, loads it as a reference image so the AI keeps
    the same person / outfit and only changes the photography setup.
    Falls back to PIL mock only if ALL real providers fail.
    """
    from app.providers.registry import get_registry
    from app.database import async_session

    update_job(job_id, status="processing", progress=10, step="Preparando geração…")

    # ── Load the original sketch as reference image ───────────────────────────
    reference_bytes: bytes | None = None
    reference_prompt = prompt

    async with async_session() as db:
        result = await db.execute(select(Design).where(Design.design_id == uuid.UUID(design_id)))
        design = result.scalar_one_or_none()
        if design and design.sketch_url:
            sketch_path = os.path.join(settings.storage_local_path, design.sketch_url)
            if os.path.exists(sketch_path):
                with open(sketch_path, "rb") as f:
                    reference_bytes = f.read()
                update_job(job_id, progress=15, step="Sketch carregado como referência…")

    # ── Build reference-aware prompt ──────────────────────────────────────────
    if reference_bytes:
        reference_prompt = (
            f"Fashion photography session. "
            f"Keep THE EXACT SAME MODEL (person) and THE IDENTICAL OUTFIT from the reference image — "
            f"same face, same hair, same skin, same clothing colors, cut, fabric, and every detail. "
            f"Do NOT alter the model's appearance or clothing in any way. "
            f"Apply ONLY this change to the photography setup: {prompt}. "
            f"Result must look like another shot from the same photoshoot."
        )

    registry = get_registry()
    update_job(job_id, progress=20, step="Selecionando provedor de imagem…")

    img_bytes, used_provider = await _try_generate(
        registry, provider_id, reference_prompt, job_id,
        reference_image_bytes=reference_bytes,
    )

    if img_bytes:
        update_job(job_id, progress=80, step="Salvando render…")
        render_url = _save_render(img_bytes, design_id)
        await _update_design_render(design_id, render_url)
        update_job(job_id, status="completed", progress=100, step="Concluído", result={
            "design_id": design_id,
            "render_url": render_url,
            "provider": used_provider,
        })
        return

    # ── Mock fallback (PIL filters) ───────────────────────────────────────────
    update_job(job_id, progress=50, step="Nenhum provedor de IA disponível — usando render mock…")
    await _mock_render_fallback(design_id, job_id, prompt)


async def _update_design_render(design_id: str, render_url: str):
    from app.database import async_session
    async with async_session() as db:
        result = await db.execute(select(Design).where(Design.design_id == uuid.UUID(design_id)))
        design = result.scalar_one_or_none()
        if design:
            design.render_url = render_url
            design.render_generated_at = datetime.now(timezone.utc)
            design.status = "render_generated"
            await db.commit()


async def _mock_render_fallback(design_id: str, job_id: str, prompt: str):
    """PIL-filter mock used when no image provider is available."""
    from PIL import Image, ImageFilter, ImageEnhance
    from app.database import async_session

    update_job(job_id, progress=60, step="Applying mock render filters…")
    await asyncio.sleep(1)

    async with async_session() as db:
        result = await db.execute(select(Design).where(Design.design_id == uuid.UUID(design_id)))
        design = result.scalar_one_or_none()
        if not design:
            update_job(job_id, status="failed", error="Design not found")
            return

        sketch_path = os.path.join(settings.storage_local_path, design.sketch_url) if design.sketch_url else None
        try:
            img = Image.open(sketch_path) if sketch_path and os.path.exists(sketch_path) else Image.new("RGB", (512, 512), (200, 180, 220))
        except Exception:
            img = Image.new("RGB", (512, 512), (200, 180, 220))

        img = img.filter(ImageFilter.SMOOTH_MORE)
        img = ImageEnhance.Color(img).enhance(1.5)
        img = ImageEnhance.Contrast(img).enhance(1.3)

        import io
        buf = io.BytesIO()
        img.save(buf, "PNG")
        render_url = _save_render(buf.getvalue(), design_id)

        design.render_url = render_url
        design.render_generated_at = datetime.now(timezone.utc)
        design.status = "render_generated"
        await db.commit()

    update_job(job_id, status="completed", progress=100, step="Done (mock)", result={
        "design_id": design_id,
        "render_url": render_url,
        "provider": "mock",
    })


async def text_to_image_task(job_id: str, prompt: str, provider_id: str | None = None):
    """
    Standalone text-to-image (no design required).
    Result stored as an absolute URL or relative path in job.result.image_url.
    Tries every configured provider before failing.
    """
    from app.providers.registry import get_registry

    update_job(job_id, status="processing", progress=15, step="Selecionando provedor de imagem…")

    registry = get_registry()
    img_bytes, used_provider = await _try_generate(registry, provider_id, prompt, job_id)

    if not img_bytes:
        update_job(job_id, status="failed", error="Nenhum provedor de imagem disponível. Configure uma API key.")
        return

    update_job(job_id, progress=80, step="Salvando imagem…")

    gen_dir = os.path.join(settings.storage_local_path, "generated")
    os.makedirs(gen_dir, exist_ok=True)
    ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    filename = f"gen_{ts}_{job_id[:8]}.png"
    save_path = os.path.join(gen_dir, filename)
    with open(save_path, "wb") as f:
        f.write(img_bytes)

    image_url = f"generated/{filename}"
    update_job(job_id, status="completed", progress=100, step="Concluído", result={
        "image_url": image_url,
        "render_url": image_url,
        "provider": used_provider,
    })


# ── Endpoints ─────────────────────────────────────────────────────────────────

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
    background_tasks.add_task(
        ai_render_task,
        str(design_id),
        job_id,
        body.prompt,
        getattr(body, "provider_id", None),
    )

    return APIResponse(data=JobResponse(
        job_id=job_id,
        status="queued",
        estimated_duration_seconds=15,
        polling_interval_seconds=1,
    ))


class TextToImageRequest(BaseModel):
    prompt: str
    provider_id: str | None = None


@router.post("/generate", response_model=APIResponse)
async def generate_text_to_image(
    body: TextToImageRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Standalone text-to-image — no sketch/design required.
    Returns a job_id; poll /api/v1/jobs/{job_id} for the result.
    result.image_url  →  relative path served under /uploads/
    """
    job_id = create_job("text_to_image")
    background_tasks.add_task(text_to_image_task, job_id, body.prompt, body.provider_id)

    return APIResponse(data=JobResponse(
        job_id=job_id,
        status="queued",
        estimated_duration_seconds=20,
        polling_interval_seconds=1,
    ))


# ── Generate sketch from prompt ───────────────────────────────────────────────

async def generate_sketch_from_prompt_task(
    job_id: str,
    brand_id: str,
    designer_id: str,
    prompt: str,
    provider_id: str | None = None,
):
    """
    Generate an image from a text prompt using AI, then save it as a Design sketch.
    Tries every configured provider before failing.
    job.result → { design_id, sketch_url, provider }
    """
    from app.providers.registry import get_registry
    from app.database import async_session
    from PIL import Image
    import io as _io

    update_job(job_id, status="processing", progress=10, step="Selecionando provedor de imagem…")

    registry = get_registry()
    img_bytes, used_provider = await _try_generate(registry, provider_id, prompt, job_id)

    if not img_bytes:
        update_job(job_id, status="failed", error="Nenhum provedor de imagem disponível. Configure uma API key.")
        return

    update_job(job_id, progress=65, step="Salvando sketch…")

    try:
        # Process and resize
        design_id = str(uuid.uuid4())
        sketch_dir = os.path.join(settings.storage_local_path, "sketches", brand_id, design_id)
        os.makedirs(sketch_dir, exist_ok=True)
        ts = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
        sketch_filename = f"{ts}.png"
        sketch_path = os.path.join(sketch_dir, sketch_filename)

        img = Image.open(_io.BytesIO(img_bytes))
        img.thumbnail((512, 512), Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (512, 512), (255, 255, 255))
        offset = ((512 - img.width) // 2, (512 - img.height) // 2)
        canvas.paste(img, offset)
        canvas.save(sketch_path, "PNG")

        sketch_url = f"sketches/{brand_id}/{design_id}/{sketch_filename}"

        update_job(job_id, progress=85, step="Criando design…")

        async with async_session() as db:
            design = Design(
                design_id=uuid.UUID(design_id),
                brand_id=uuid.UUID(brand_id),
                designer_id=uuid.UUID(designer_id),
                sketch_url=sketch_url,
                sketch_upload_date=datetime.now(timezone.utc),
                status="sketch",
                metadata_json={"user_notes": prompt, "generated_from_prompt": True},
            )
            db.add(design)
            await db.commit()

        update_job(job_id, status="completed", progress=100, step="Sketch criado!", result={
            "design_id": design_id,
            "sketch_url": sketch_url,
            "provider": used_provider,
        })

    except Exception as e:
        update_job(job_id, status="failed", error=str(e))


class GenerateSketchRequest(BaseModel):
    prompt: str
    provider_id: str | None = None
    attributes: dict | None = None


@router.post("/generate-sketch", response_model=APIResponse)
async def generate_sketch_from_prompt(
    body: GenerateSketchRequest,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
):
    """
    Generate a sketch/design from a text prompt using AI.
    Returns job_id; poll /api/v1/jobs/{job_id} for design_id + sketch_url.
    """
    job_id = create_job("generate_sketch")
    background_tasks.add_task(
        generate_sketch_from_prompt_task,
        job_id,
        str(current_user.brand_id),
        str(current_user.user_id),
        body.prompt,
        body.provider_id,
    )
    return APIResponse(data=JobResponse(
        job_id=job_id,
        status="queued",
        estimated_duration_seconds=25,
        polling_interval_seconds=1,
    ))
