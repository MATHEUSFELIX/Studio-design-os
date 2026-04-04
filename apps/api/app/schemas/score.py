from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class ScoreBreakdown(BaseModel):
    creative_score: float
    commercial_score: float
    brand_fit_score: float
    risk_score: float
    marketability_score: float
    composite_score: float


class ScoreResponse(BaseModel):
    design_id: UUID
    scores: ScoreBreakdown
    creative_breakdown: dict | None = None
    commercial_breakdown: dict | None = None
    risk_breakdown: dict | None = None
    model_version: str | None = None
    execution_time_ms: int | None = None
    calculated_at: datetime

    model_config = {"from_attributes": True}


class RecommendationResponse(BaseModel):
    recommendation_id: UUID
    design_id: UUID
    recommendation_type: str
    recommendation_depth: int | None = None
    rationale: str | None = None
    strengths: list[str] | None = None
    alerts: list[str] | None = None
    next_action: str | None = None
    narrative: str | None = None
    confidence_score: float | None = None
    generated_at: datetime

    model_config = {"from_attributes": True}


class CollectionCreateRequest(BaseModel):
    brand_id: UUID
    collection_name: str
    collection_season: str | None = None
    planned_launch_date: str | None = None
    target_revenue: float | None = None
    target_margin_pct: float | None = None
    target_hit_rate_pct: float | None = None


class CollectionResponse(BaseModel):
    collection_id: UUID
    brand_id: UUID
    collection_name: str | None = None
    collection_season: str | None = None
    status: str
    num_designs_total: int
    num_designs_approved: int
    created_at: datetime

    model_config = {"from_attributes": True}


class SimulationRequest(BaseModel):
    total_skus: int = 45
    target_margin_pct: float = 42.0
    target_hit_rate_pct: float = 70.0
    novelty_ratio_min: float = 0.20
    markdown_tolerance: float = 0.15


class ScenarioResult(BaseModel):
    name: str
    total_skus: int
    projected_margin_pct: float
    projected_hit_rate_pct: float
    projected_markdown_risk: float
    projected_revenue: float
    mix: dict


class SimulationResponse(BaseModel):
    collection_id: UUID
    scenarios: list[ScenarioResult]
