import uuid
from datetime import datetime, timezone
from sqlalchemy import String, DateTime, ForeignKey, CheckConstraint, Numeric, Text, Index, LargeBinary
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID, JSONB

from app.database import Base


class Design(Base):
    __tablename__ = "designs"

    design_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    brand_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("brands.brand_id", ondelete="CASCADE"), nullable=False)
    designer_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.user_id"), nullable=False)
    sketch_url: Mapped[str | None] = mapped_column(Text)
    sketch_upload_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    render_url: Mapped[str | None] = mapped_column(Text)
    render_generated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    flat_drawing_url: Mapped[str | None] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(50), default="sketch")
    metadata_json: Mapped[dict | None] = mapped_column("metadata", JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    brand = relationship("Brand", back_populates="designs")
    designer = relationship("User")
    attributes = relationship("DesignAttribute", back_populates="design", uselist=False, cascade="all, delete-orphan")
    variations = relationship("DesignVariation", back_populates="design", cascade="all, delete-orphan")
    scores = relationship("DesignScore", back_populates="design", cascade="all, delete-orphan")
    recommendations = relationship("DesignRecommendation", back_populates="design", cascade="all, delete-orphan")

    __table_args__ = (
        CheckConstraint(
            "status IN ('sketch', 'render_generated', 'scored', 'approved', 'in_production', 'launched', 'archived')",
            name="ck_designs_status",
        ),
        Index("idx_designs_brand_status", "brand_id", "status"),
        Index("idx_designs_created_at", "created_at"),
        Index("idx_designs_designer_id", "designer_id"),
    )


class DesignAttribute(Base):
    __tablename__ = "design_attributes"

    design_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), primary_key=True)
    silhueta: Mapped[str | None] = mapped_column(String(50))
    comprimento: Mapped[str | None] = mapped_column(String(50))
    decote: Mapped[str | None] = mapped_column(String(50))
    manga: Mapped[str | None] = mapped_column(String(50))
    tecido_primario: Mapped[str | None] = mapped_column(String(50))
    peso_tecido: Mapped[str | None] = mapped_column(String(50))
    textura: Mapped[str | None] = mapped_column(String(50))
    cor_hex: Mapped[str | None] = mapped_column(String(7))
    cor_pantone: Mapped[str | None] = mapped_column(String(20))
    cor_familia: Mapped[str | None] = mapped_column(String(50))
    categoria: Mapped[str | None] = mapped_column(String(50))
    ocasiao: Mapped[dict | None] = mapped_column(JSONB, default=list)
    sazonalidade: Mapped[str | None] = mapped_column(String(50))
    faixa_preco_min: Mapped[float | None] = mapped_column(Numeric(10, 2))
    faixa_preco_max: Mapped[float | None] = mapped_column(Numeric(10, 2))
    embedding_visual: Mapped[bytes | None] = mapped_column(LargeBinary)
    embedding_conceitual: Mapped[bytes | None] = mapped_column(LargeBinary)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    design = relationship("Design", back_populates="attributes")

    __table_args__ = (
        Index("idx_design_attrs_categoria", "categoria"),
        Index("idx_design_attrs_silhueta", "silhueta"),
    )


class DesignVariation(Base):
    __tablename__ = "design_variations"

    variation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    design_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("designs.design_id", ondelete="CASCADE"), nullable=False)
    variation_type: Mapped[str] = mapped_column(String(50))
    variation_render_url: Mapped[str | None] = mapped_column(Text)
    variation_attributes: Mapped[dict | None] = mapped_column(JSONB, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    design = relationship("Design", back_populates="variations")

    __table_args__ = (
        CheckConstraint(
            "variation_type IN ('color_swap', 'material_swap', 'print', 'tryon', 'flat')",
            name="ck_design_variations_type",
        ),
        Index("idx_design_variations_design_id", "design_id"),
    )
