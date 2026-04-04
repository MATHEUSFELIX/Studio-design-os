import uuid
import asyncio
import time
from datetime import datetime, timezone
from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import selectinload

from app.database import get_db, async_session
from app.models.design import Design
from app.models.score import DesignScore
from app.models.recommendation import DesignRecommendation
from app.schemas.common import APIResponse, JobResponse
from app.schemas.score import ScoreResponse, ScoreBreakdown, RecommendationResponse
from app.middleware.auth import get_current_user, CurrentUser
from app.middleware.error_handler import NotFoundError
from app.services.job_store import create_job, update_job
from app.agents.concept_scoring import ConceptScoringAgent
from app.agents.commercial_analysis import CommercialAnalysisAgent
from app.agents.brand_guardian import BrandGuardianAgent
from app.agents.risk_assessment import RiskAssessmentAgent

router = APIRouter()

concept_agent = ConceptScoringAgent()
commercial_agent = CommercialAnalysisAgent()
brand_agent = BrandGuardianAgent()
risk_agent = RiskAssessmentAgent()


def generate_recommendation(scores: dict) -> dict:
    composite = scores["composite_score"]
    risk = scores["risk_score"]

    if composite >= 75 and risk <= 20:
        rec_type, depth = "VOLUME", 800
    elif composite >= 75 and risk <= 40:
        rec_type, depth = "CÁPSULA", 250
    elif composite >= 60:
        rec_type, depth = "TEST", 75
    else:
        rec_type, depth = "REJECT", 0

    strengths = []
    alerts = []

    if scores["creative_score"] >= 70:
        strengths.append("High creative originality")
    if scores["commercial_score"] >= 70:
        strengths.append("Strong commercial demand signal")
    if scores["brand_fit_score"] >= 80:
        strengths.append("Excellent brand DNA alignment")
    if scores["marketability_score"] >= 70:
        strengths.append("Strong storytelling and campaign potential")

    if risk > 30:
        alerts.append("Elevated risk score — consider limited initial depth")
    if scores["brand_fit_score"] < 60:
        alerts.append("Low brand fit — review with brand director")
    if scores["commercial_score"] < 50:
        alerts.append("Weak commercial signal — may underperform")

    rationale = f"Design scored {composite:.0f}/100 composite with {risk:.0f} risk. "
    if rec_type == "VOLUME":
        rationale += "Strong across all dimensions — recommended for volume production."
    elif rec_type == "CÁPSULA":
        rationale += "Good potential with moderate risk — suitable for capsule collection."
    elif rec_type == "TEST":
        rationale += "Promising but needs market validation — recommended for test run."
    else:
        rationale += "Does not meet minimum thresholds — consider revision or rejection."

    return {
        "recommendation_type": rec_type,
        "recommendation_depth": depth,
        "rationale": rationale,
        "strengths": strengths,
        "alerts": alerts,
        "next_action": f"{'Proceed with' if rec_type != 'REJECT' else 'Revise design or'} {rec_type.lower()} ({depth} units)" if depth > 0 else "Revise design and resubmit",
        "confidence_score": round(70 + (composite - 50) * 0.3, 1),
    }


async def _score_design_task(design_id: str, job_id: str):
    start = time.time()
    update_job(job_id, status="processing", progress=10, step="Loading design data")

    async with async_session() as db:
        result = await db.execute(
            select(Design).options(selectinload(Design.attributes), selectinload(Design.brand))
            .where(Design.design_id == uuid.UUID(design_id))
        )
        design = result.scalar_one_or_none()
        if not design:
            update_job(job_id, status="failed", error="Design not found")
            return

        design_data = {
            "design_id": str(design.design_id),
            "render_url": design.render_url,
            "attributes": {},
            "brand": {"positioning": design.brand.positioning if design.brand else "mid-market"},
        }
        if design.attributes:
            design_data["attributes"] = {
                "categoria": design.attributes.categoria,
                "silhueta": design.attributes.silhueta,
                "tecido_primario": design.attributes.tecido_primario,
                "sazonalidade": design.attributes.sazonalidade,
                "ocasiao": design.attributes.ocasiao or [],
                "faixa_preco_min": float(design.attributes.faixa_preco_min or 0),
                "faixa_preco_max": float(design.attributes.faixa_preco_max or 0),
            }

        update_job(job_id, progress=30, step="Running BrainAgent scoring (5 agents in parallel)")

        creative_result, commercial_result, brand_result, risk_result = await asyncio.gather(
            concept_agent.evaluate(design_data),
            commercial_agent.evaluate(design_data),
            brand_agent.evaluate(design_data),
            risk_agent.evaluate(design_data),
        )

        # Marketability mock
        import random
        marketability_score = round(random.uniform(55, 85), 2)

        composite = round(
            0.20 * creative_result.score +
            0.20 * commercial_result.score +
            0.20 * brand_result.score +
            0.20 * (100 - risk_result.score) +
            0.20 * marketability_score,
            2,
        )

        update_job(job_id, progress=70, step="Generating recommendation")

        scores_dict = {
            "creative_score": creative_result.score,
            "commercial_score": commercial_result.score,
            "brand_fit_score": brand_result.score,
            "risk_score": risk_result.score,
            "marketability_score": marketability_score,
            "composite_score": composite,
        }

        elapsed_ms = int((time.time() - start) * 1000)

        score_record = DesignScore(
            design_id=uuid.UUID(design_id),
            creative_score=creative_result.score,
            commercial_score=commercial_result.score,
            brand_fit_score=brand_result.score,
            risk_score=risk_result.score,
            marketability_score=marketability_score,
            composite_score=composite,
            creative_breakdown=creative_result.breakdown,
            commercial_breakdown=commercial_result.breakdown,
            risk_breakdown=risk_result.breakdown,
            model_version="brainagent-mock-v1.0",
            execution_time_ms=elapsed_ms,
        )
        db.add(score_record)

        rec_data = generate_recommendation(scores_dict)
        recommendation = DesignRecommendation(
            design_id=uuid.UUID(design_id),
            **rec_data,
            model_version="brainagent-mock-v1.0",
        )
        db.add(recommendation)

        design.status = "scored"
        await db.commit()

        update_job(job_id, status="completed", progress=100, step="Done", result={
            "design_id": design_id,
            "scores": scores_dict,
            "recommendation": rec_data,
            "execution_time_ms": elapsed_ms,
        })


@router.post("/{design_id}/score", response_model=APIResponse)
async def score_design(
    design_id: uuid.UUID,
    background_tasks: BackgroundTasks,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Design).where(Design.design_id == design_id))
    if not result.scalar_one_or_none():
        raise NotFoundError("Design", str(design_id))

    job_id = create_job("score")
    background_tasks.add_task(_score_design_task, str(design_id), job_id)

    return APIResponse(data=JobResponse(job_id=job_id, estimated_duration_seconds=5))


@router.get("/{design_id}/scores", response_model=APIResponse)
async def get_scores(
    design_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(DesignScore).where(DesignScore.design_id == design_id)
        .order_by(DesignScore.calculation_timestamp.desc()).limit(1)
    )
    score = result.scalar_one_or_none()
    if not score:
        raise NotFoundError("Scores", str(design_id))

    return APIResponse(data=ScoreResponse(
        design_id=design_id,
        scores=ScoreBreakdown(
            creative_score=float(score.creative_score or 0),
            commercial_score=float(score.commercial_score or 0),
            brand_fit_score=float(score.brand_fit_score or 0),
            risk_score=float(score.risk_score or 0),
            marketability_score=float(score.marketability_score or 0),
            composite_score=float(score.composite_score or 0),
        ),
        creative_breakdown=score.creative_breakdown,
        commercial_breakdown=score.commercial_breakdown,
        risk_breakdown=score.risk_breakdown,
        model_version=score.model_version,
        execution_time_ms=score.execution_time_ms,
        calculated_at=score.calculation_timestamp,
    ))


@router.get("/{design_id}/recommendations", response_model=APIResponse)
async def get_recommendations(
    design_id: uuid.UUID,
    current_user: CurrentUser = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(DesignRecommendation).where(DesignRecommendation.design_id == design_id)
        .order_by(DesignRecommendation.generated_at.desc()).limit(1)
    )
    rec = result.scalar_one_or_none()
    if not rec:
        raise NotFoundError("Recommendation", str(design_id))

    return APIResponse(data=RecommendationResponse.model_validate(rec))
