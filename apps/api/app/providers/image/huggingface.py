"""Hugging Face Inference API image generation provider."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class HuggingFaceImageProvider(ImageProvider):
    provider_id = "huggingface_image"
    display_name = "Hugging Face"
    is_local = False
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_TO_IMAGE,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api-inference.huggingface.co"
        self._default_model: str = "stabilityai/stable-diffusion-xl-base-1.0"
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        self._api_key = config.api_key
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=120.0,
        )

    async def health_check(self) -> bool:
        if not self._api_key:
            return False
        try:
            client = self._get_client()
            resp = await client.get(f"/status/{self._default_model}")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {"id": "stabilityai/stable-diffusion-xl-base-1.0", "name": "SDXL Base", "description": "Stable Diffusion XL"},
            {"id": "runwayml/stable-diffusion-v1-5", "name": "SD 1.5", "description": "Classic Stable Diffusion"},
            {"id": "black-forest-labs/FLUX.1-dev", "name": "FLUX.1 Dev", "description": "FLUX open model"},
            {"id": "black-forest-labs/FLUX.1-schnell", "name": "FLUX.1 Schnell", "description": "Fast FLUX"},
            {"id": "CompVis/stable-diffusion-v1-4", "name": "SD 1.4", "description": "Original SD model"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=120.0,
        )

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        payload: dict = {"inputs": request.prompt}
        parameters: dict = {}
        if request.negative_prompt:
            parameters["negative_prompt"] = request.negative_prompt
        if request.guidance_scale:
            parameters["guidance_scale"] = request.guidance_scale
        if request.num_steps:
            parameters["num_inference_steps"] = request.num_steps
        if request.seed is not None:
            parameters["seed"] = request.seed
        if request.width:
            parameters["width"] = request.width
        if request.height:
            parameters["height"] = request.height
        if parameters:
            payload["parameters"] = parameters

        try:
            resp = await client.post(
                f"/models/{model}",
                json=payload,
                headers={"Accept": "image/png"},
            )
            resp.raise_for_status()

            # HF returns raw image bytes
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_data=[resp.content],
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )
