import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Numeric, Text, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class DesignRecommendation(Base):
    __tablename__ = "design_recommendations"

    recommendation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    design_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    recommendation_type: Mapped[str | None] = mapped_column(String(50))
    recommendation_depth: Mapped[int | None] = mapped_column()
    rationale: Mapped[str | None] = mapped_column(Text)
    strengths: Mapped[dict | None] = mapped_column(JSONB)
    alerts: Mapped[dict | None] = mapped_column(JSONB)
    next_action: Mapped[str | None] = mapped_column(Text)
    narrative: Mapped[str | None] = mapped_column(Text)
    model_version: Mapped[str | None] = mapped_column(String(50))
    confidence_score: Mapped[float | None] = mapped_column(Numeric(5, 2))

    design = relationship("Design", back_populates="recommendations")

    __table_args__ = (
        CheckConstraint(
            "recommendation_type IN ('VOLUME', 'CÁPSULA', 'TEST', 'REJECT')",
            name="ck_design_recommendations_type",
        ),
        Index("idx_design_recommendations_design_id", "design_id"),
    )
