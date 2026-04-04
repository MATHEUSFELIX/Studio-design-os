import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Boolean, DateTime, ForeignKey, Text, LargeBinary, Index, CheckConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID

from app.database import Base


class BrandCustomStyle(Base):
    __tablename__ = "brand_custom_styles"

    style_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    brand_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("brands.brand_id", ondelete="CASCADE"), nullable=False)
    style_name: Mapped[str | None] = mapped_column(String(255))
    style_type: Mapped[str | None] = mapped_column(String(50))
    training_images_count: Mapped[int | None] = mapped_column(Integer)
    embedding_vector: Mapped[bytes | None] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    trained_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    model_version: Mapped[str | None] = mapped_column(String(50))
    model_weights_s3_path: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)

    brand = relationship("Brand", back_populates="custom_styles")

    __table_args__ = (
        CheckConstraint(
            "style_type IN ('moodboard', 'object', 'material', 'graphic', 'people')",
            name="ck_custom_styles_type",
        ),
        Index("idx_custom_styles_brand_id", "brand_id"),
    )
