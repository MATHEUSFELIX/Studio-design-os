from pydantic import BaseModel
from uuid import UUID
from datetime import datetime


class DesignAttributesSchema(BaseModel):
    silhueta: str | None = None
    comprimento: str | None = None
    decote: str | None = None
    manga: str | None = None
    tecido_primario: str | None = None
    peso_tecido: str | None = None
    textura: str | None = None
    cor_hex: str | None = None
    cor_pantone: str | None = None
    cor_familia: str | None = None
    categoria: str | None = None
    ocasiao: list[str] | None = None
    sazonalidade: str | None = None
    faixa_preco_min: float | None = None
    faixa_preco_max: float | None = None

    model_config = {"from_attributes": True}


class DesignUploadResponse(BaseModel):
    design_id: UUID
    status: str
    sketch_url: str
    created_at: datetime


class DesignResponse(BaseModel):
    design_id: UUID
    brand_id: UUID
    designer_id: UUID
    sketch_url: str | None = None
    render_url: str | None = None
    flat_drawing_url: str | None = None
    status: str
    metadata_json: dict | None = None
    attributes: DesignAttributesSchema | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DesignUpdate(BaseModel):
    status: str | None = None
    metadata_json: dict | None = None


class DesignListResponse(BaseModel):
    total: int
    limit: int
    offset: int
    designs: list[DesignResponse]


class RenderRequest(BaseModel):
    prompt: str | None = "professional photoshoot, elegant fashion design, premium"
    negative_prompt: str | None = "blurry, low quality, distorted"
    num_inference_steps: int = 25
    provider_id: str | None = None


class ColorSwapRequest(BaseModel):
    new_color_hex: str
    num_variations: int = 1


class MaterialSwapRequest(BaseModel):
    material: str
    num_variations: int = 1


class PrintPlacementRequest(BaseModel):
    placement_zone: str = "chest"
    num_variations: int = 1


class BatchVariationRequest(BaseModel):
    colors: list[str] | None = None
    materials: list[str] | None = None
    prints: list[str] | None = None


class TryOnRequest(BaseModel):
    model_ids: list[str] = ["model_1"]
    poses: list[str] = ["front"]
    backgrounds: list[str] = ["white"]


class VariationResponse(BaseModel):
    variation_id: UUID
    variation_type: str
    variation_render_url: str | None = None
    variation_attributes: dict | None = None
    created_at: datetime

    model_config = {"from_attributes": True}
