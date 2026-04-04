import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.database import get_db
from app.models.user import User
from app.models.design import Design
from app.models.brand import Brand
from app.schemas.user import UserResponse
from app.schemas.common import APIResponse
from app.middleware.auth import require_role, CurrentUser

router = APIRouter()


@router.get("/users", response_model=APIResponse)
async def list_users(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    current_user: CurrentUser = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(User).where(User.brand_id == current_user.brand_id)
        .limit(limit).offset(offset)
    )
    users = result.scalars().all()
    return APIResponse(data=[UserResponse.model_validate(u) for u in users])


@router.get("/stats", response_model=APIResponse)
async def get_stats(
    current_user: CurrentUser = Depends(require_role("admin", "product_manager")),
    db: AsyncSession = Depends(get_db),
):
    brand_id = current_user.brand_id

    total_designs = (await db.execute(
        select(func.count()).where(Design.brand_id == brand_id)
    )).scalar() or 0

    total_users = (await db.execute(
        select(func.count()).where(User.brand_id == brand_id)
    )).scalar() or 0

    designs_by_status = {}
    for status in ["sketch", "render_generated", "scored", "approved", "in_production", "launched"]:
        count = (await db.execute(
            select(func.count()).where(Design.brand_id == brand_id, Design.status == status)
        )).scalar() or 0
        designs_by_status[status] = count

    return APIResponse(data={
        "total_designs": total_designs,
        "total_users": total_users,
        "designs_by_status": designs_by_status,
    })


@router.get("/settings", response_model=APIResponse)
async def get_settings(
    current_user: CurrentUser = Depends(require_role("admin")),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Brand).where(Brand.brand_id == current_user.brand_id))
    brand = result.scalar_one_or_none()
    return APIResponse(data={
        "brand_id": str(brand.brand_id) if brand else None,
        "brand_name": brand.brand_name if brand else None,
        "positioning": brand.positioning if brand else None,
        "metadata": brand.metadata_json if brand else {},
    })
