import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload

from app.database import get_db
from app.models.collection import Collection, CollectionDesign
from app.models.design import Design
from app.models.score import DesignScore
from app.schemas.score import (
    CollectionCreateRequest, CollectionResponse,
    SimulationRequest, SimulationResponse, ScenarioResult,
)
from app.schemas.common import APIResponse
from app.middleware.auth import get_current_user, CurrentUser
from app.middleware.error_handler import NotFoundError
from app.agents.assortment_strategist import AssortmentStrategistAgent

router = APIRouter()
assortment_agent = AssortmentStrategistAgent()


@router.post("", response_model=APIResponse)
async def create_collection(
    body: CollectionCreateRequest,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    collection = Collection(
        brand_id=body.brand_id,
        collection_name=body.collection_name,
        collection_season=body.collection_season,
        target_revenue=body.target_revenue,
        target_margin_pct=body.target_margin_pct,
        target_hit_rate_pct=body.target_hit_rate_pct,
    )
    db.add(collection)
    await db.flush()
    await db.refresh(collection)

    return APIResponse(data=CollectionResponse.model_validate(collection))


@router.get("/{collection_id}", response_model=APIResponse)
async def get_collection(
    collection_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Collection).where(Collection.collection_id == collection_id)
    )
    collection = result.scalar_one_or_none()
    if not collection:
        raise NotFoundError("Collection", str(collection_id))
    return APIResponse(data=CollectionResponse.model_validate(collection))


@router.post("/{collection_id}/designs/{design_id}", response_model=APIResponse)
async def add_design_to_collection(
    collection_id: uuid.UUID,
    design_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    cd = CollectionDesign(collection_id=collection_id, design_id=design_id)
    db.add(cd)
    await db.flush()

    # Update count
    count = (await db.execute(
        select(func.count()).where(CollectionDesign.collection_id == collection_id)
    )).scalar() or 0
    await db.execute(
        select(Collection).where(Collection.collection_id == collection_id)
    )
    result = await db.execute(select(Collection).where(Collection.collection_id == collection_id))
    coll = result.scalar_one()
    coll.num_designs_total = count
    await db.flush()

    return APIResponse(data={"added": True, "collection_id": str(collection_id), "design_id": str(design_id)})


@router.post("/{collection_id}/simulate", response_model=APIResponse)
async def simulate_collection(
    collection_id: uuid.UUID,
    body: SimulationRequest,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Get all designs in collection with their scores
    result = await db.execute(
        select(CollectionDesign).where(CollectionDesign.collection_id == collection_id)
    )
    collection_designs = result.scalars().all()

    designs_with_scores = []
    for cd in collection_designs:
        score_result = await db.execute(
            select(DesignScore).where(DesignScore.design_id == cd.design_id)
            .order_by(DesignScore.calculation_timestamp.desc()).limit(1)
        )
        score = score_result.scalar_one_or_none()
        designs_with_scores.append({
            "design_id": str(cd.design_id),
            "composite_score": float(score.composite_score) if score else 50,
        })

    scenarios = await assortment_agent.generate_scenarios(
        designs_with_scores,
        {
            "total_skus": body.total_skus,
            "target_margin_pct": body.target_margin_pct,
            "target_hit_rate_pct": body.target_hit_rate_pct,
            "novelty_ratio_min": body.novelty_ratio_min,
        },
    )

    return APIResponse(data=SimulationResponse(
        collection_id=collection_id,
        scenarios=[ScenarioResult(**s) for s in scenarios],
    ))
