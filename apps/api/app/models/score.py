import uuid
from datetime import datetime, timezone
from sqlalchemy import Numeric, Integer, String, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class DesignScore(Base):
    __tablename__ = "design_scores"

    design_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), primary_key=True)
    calculation_timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True, default=lambda: datetime.now(timezone.utc))
    creative_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    commercial_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    brand_fit_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    risk_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    marketability_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    composite_score: Mapped[float | None] = mapped_column(Numeric(5, 2))
    creative_breakdown: Mapped[dict | None] = mapped_column(JSONB)
    commercial_breakdown: Mapped[dict | None] = mapped_column(JSONB)
    risk_breakdown: Mapped[dict | None] = mapped_column(JSONB)
    model_version: Mapped[str | None] = mapped_column(String(50))
    execution_time_ms: Mapped[int | None] = mapped_column(Integer)

    design = relationship("Design", back_populates="scores")

    __table_args__ = (
        Index("idx_design_scores_design_id", "design_id"),
        Index("idx_design_scores_composite", "composite_score"),
    )


class DesignSimilarity(Base):
    __tablename__ = "design_similarities"

    design_id_1: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), primary_key=True)
    design_id_2: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), primary_key=True)
    similarity_score: Mapped[float | None] = mapped_column(Numeric(5, 4))
    similarity_type: Mapped[str | None] = mapped_column(String(50))
    cannibalization_index: Mapped[float | None] = mapped_column(Numeric(5, 4))
    calculated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        CheckConstraint(
            "similarity_type IN ('visual', 'conceptual', 'semantic')",
            name="ck_design_similarities_type",
        ),
    )
