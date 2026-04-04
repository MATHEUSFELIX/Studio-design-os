import uuid
import os
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, UploadFile, File, Form, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from PIL import Image
import io

from app.database import get_db
from app.config import get_settings
from app.models.design import Design, DesignAttribute
from app.schemas.design import (
    DesignUploadResponse, DesignResponse, DesignUpdate,
    DesignListResponse, DesignAttributesSchema,
)
from app.schemas.common import APIResponse
from app.middleware.auth import get_current_user, CurrentUser
from app.middleware.error_handler import NotFoundError, ValidationError

router = APIRouter()
settings = get_settings()


@router.post("/upload", response_model=APIResponse)
async def upload_sketch(
    file: UploadFile = File(...),
    brand_id: str = Form(...),
    user_notes: str = Form(""),
    attributes: str = Form("{}"),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type not in ("image/jpeg", "image/png"):
        raise ValidationError("Only JPG and PNG formats are accepted")

    contents = await file.read()
    if len(contents) > 20 * 1024 * 1024:
        raise ValidationError("File size must be less than 20MB")

    img = Image.open(io.BytesIO(contents))
    if img.width < 256 or img.height < 256:
        raise ValidationError("Image must be at least 256x256 pixels")

    # Resize to 512x512 preserving aspect ratio
    img.thumbnail((512, 512), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (512, 512), (255, 255, 255))
    offset = ((512 - img.width) // 2, (512 - img.height) // 2)
    canvas.paste(img, offset)

    design_id = uuid.uuid4()
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S")
    save_dir = os.path.join(settings.storage_local_path, "sketches", str(brand_id), str(design_id))
    os.makedirs(save_dir, exist_ok=True)
    save_path = os.path.join(save_dir, f"{timestamp}.png")
    canvas.save(save_path, "PNG")

    sketch_url = f"sketches/{brand_id}/{design_id}/{timestamp}.png"

    design = Design(
        design_id=design_id,
        brand_id=uuid.UUID(brand_id),
        designer_id=current_user.user_id,
        sketch_url=sketch_url,
        sketch_upload_date=datetime.now(timezone.utc),
        status="sketch",
        metadata_json={"user_notes": user_notes},
    )
    db.add(design)

    import json
    attrs_dict = json.loads(attributes) if attributes != "{}" else {}
    if attrs_dict:
        attr = DesignAttribute(design_id=design_id, **attrs_dict)
        db.add(attr)

    await db.flush()

    return APIResponse(
        data=DesignUploadResponse(
            design_id=design_id,
            status="sketch",
            sketch_url=sketch_url,
            created_at=design.created_at,
        )
    )


@router.get("/{design_id}", response_model=APIResponse)
async def get_design(
    design_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Design)
        .options(selectinload(Design.attributes))
        .where(Design.design_id == design_id, Design.brand_id == current_user.brand_id)
    )
    design = result.scalar_one_or_none()
    if not design:
        raise NotFoundError("Design", str(design_id))
    return APIResponse(data=DesignResponse.model_validate(design))


@router.get("", response_model=APIResponse)
async def list_designs(
    brand_id: uuid.UUID | None = None,
    status: str | None = None,
    category: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    bid = brand_id or current_user.brand_id
    query = select(Design).options(selectinload(Design.attributes)).where(Design.brand_id == bid)

    if status:
        query = query.where(Design.status == status)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    query = query.order_by(Design.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    designs = result.scalars().all()

    return APIResponse(
        data=DesignListResponse(
            total=total,
            limit=limit,
            offset=offset,
            designs=[DesignResponse.model_validate(d) for d in designs],
        )
    )


@router.patch("/{design_id}", response_model=APIResponse)
async def update_design(
    design_id: uuid.UUID,
    body: DesignUpdate,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Design).where(Design.design_id == design_id, Design.brand_id == current_user.brand_id)
    )
    design = result.scalar_one_or_none()
    if not design:
        raise NotFoundError("Design", str(design_id))

    if body.status:
        design.status = body.status
    if body.metadata_json:
        design.metadata_json = body.metadata_json

    await db.flush()
    await db.refresh(design)
    return APIResponse(data=DesignResponse.model_validate(design))


@router.delete("/{design_id}", response_model=APIResponse)
async def delete_design(
    design_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Design).where(Design.design_id == design_id, Design.brand_id == current_user.brand_id)
    )
    design = result.scalar_one_or_none()
    if not design:
        raise NotFoundError("Design", str(design_id))

    await db.delete(design)
    return APIResponse(data={"deleted": True, "design_id": str(design_id)})
