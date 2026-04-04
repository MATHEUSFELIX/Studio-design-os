import uuid
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.design import Design, DesignAttribute, DesignVariation
from app.schemas.design import DesignResponse, DesignListResponse, VariationResponse
from app.schemas.common import APIResponse
from app.middleware.auth import get_current_user, CurrentUser

router = APIRouter()


@router.get("/search", response_model=APIResponse)
async def search_assets(
    q: str = Query("", description="Search query"),
    status: str | None = None,
    category: str | None = None,
    limit: int = Query(20, ge=1, le=100),
    offset: int = Query(0, ge=0),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = (
        select(Design)
        .outerjoin(DesignAttribute)
        .options(selectinload(Design.attributes))
        .where(Design.brand_id == current_user.brand_id)
    )

    if q:
        query = query.where(
            or_(
                Design.metadata_json["user_notes"].astext.ilike(f"%{q}%"),
                DesignAttribute.categoria.ilike(f"%{q}%"),
                DesignAttribute.silhueta.ilike(f"%{q}%"),
                DesignAttribute.cor_familia.ilike(f"%{q}%"),
                DesignAttribute.tecido_primario.ilike(f"%{q}%"),
            )
        )

    if status:
        query = query.where(Design.status == status)
    if category:
        query = query.where(DesignAttribute.categoria == category)

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar() or 0

    query = query.order_by(Design.created_at.desc()).limit(limit).offset(offset)
    result = await db.execute(query)
    designs = result.scalars().unique().all()

    return APIResponse(
        data=DesignListResponse(
            total=total, limit=limit, offset=offset,
            designs=[DesignResponse.model_validate(d) for d in designs],
        )
    )


@router.get("/compare", response_model=APIResponse)
async def compare_designs(
    design_ids: str = Query(..., description="Comma-separated design IDs"),
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    ids = [uuid.UUID(did.strip()) for did in design_ids.split(",")]
    result = await db.execute(
        select(Design)
        .options(selectinload(Design.attributes), selectinload(Design.scores))
        .where(Design.design_id.in_(ids), Design.brand_id == current_user.brand_id)
    )
    designs = result.scalars().all()
    return APIResponse(data=[DesignResponse.model_validate(d) for d in designs])
