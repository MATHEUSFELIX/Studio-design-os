import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class Brand(Base):
    __tablename__ = "brands"

    brand_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    brand_name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    positioning: Mapped[str | None] = mapped_column(String(50))
    metadata_json: Mapped[dict | None] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    users = relationship("User", back_populates="brand", cascade="all, delete-orphan")
    designs = relationship("Design", back_populates="brand", cascade="all, delete-orphan")
    custom_styles = relationship("BrandCustomStyle", back_populates="brand", cascade="all, delete-orphan")
    collections = relationship("Collection", back_populates="brand", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint(
            "positioning IN ('premium', 'fast-fashion', 'luxury', 'mid-market')",
            name="ck_brands_positioning",
        ),
    )
