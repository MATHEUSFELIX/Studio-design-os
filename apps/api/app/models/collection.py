import uuid
from datetime import datetime, date, timezone
from sqlalchemy import String, Integer, Numeric, Date, DateTime, ForeignKey, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class Collection(Base):
    __tablename__ = "collections"

    collection_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    brand_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("brands.brand_id", ondelete="CASCADE"), nullable=False)
    collection_name: Mapped[str | None] = mapped_column(String(255))
    collection_season: Mapped[str | None] = mapped_column(String(50))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    status: Mapped[str] = mapped_column(String(50), default="planning")
    planned_launch_date: Mapped[date | None] = mapped_column(Date)
    actual_launch_date: Mapped[date | None] = mapped_column(Date)
    num_designs_total: Mapped[int] = mapped_column(Integer, default=0)
    num_designs_approved: Mapped[int] = mapped_column(Integer, default=0)
    num_designs_launched: Mapped[int] = mapped_column(Integer, default=0)
    target_revenue: Mapped[float | None] = mapped_column(Numeric(15, 2))
    target_margin_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))
    target_hit_rate_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))
    actual_revenue: Mapped[float | None] = mapped_column(Numeric(15, 2))
    actual_margin_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))
    actual_hit_rate_pct: Mapped[float | None] = mapped_column(Numeric(5, 2))

    brand = relationship("Brand", back_populates="collections")
    designs = relationship("CollectionDesign", back_populates="collection", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint(
            "status IN ('planning', 'approved', 'in_production', 'launched', 'closed')",
            name="ck_collections_status",
        ),
        Index("idx_collections_brand_season", "brand_id", "collection_season"),
    )


class CollectionDesign(Base):
    __tablename__ = "collection_designs"

    collection_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("collections.collection_id", ondelete="CASCADE"), primary_key=True)
    design_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), primary_key=True)
    depth: Mapped[int | None] = mapped_column(Integer)
    price_point: Mapped[float | None] = mapped_column(Numeric(10, 2))
    recommendation_type: Mapped[str | None] = mapped_column(String(50))
    approved_by_user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id"))
    approved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    collection = relationship("Collection", back_populates="designs")
    design = relationship("Design")
