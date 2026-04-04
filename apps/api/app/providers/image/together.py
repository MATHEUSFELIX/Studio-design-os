"""Together AI image generation provider."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class TogetherImageProvider(ImageProvider):
    provider_id = "together_image"
    display_name = "Together AI (Image)"
    is_local = False
    capabilities = [ModelCapability.IMAGE_GENERATION]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api.together.xyz/v1"
        self._default_model: str = "black-forest-labs/FLUX.1-schnell-Free"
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
            resp = await client.get("/models")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {"id": "black-forest-labs/FLUX.1-schnell-Free", "name": "FLUX.1 Schnell (Free)", "description": "Free fast FLUX"},
            {"id": "black-forest-labs/FLUX.1-schnell", "name": "FLUX.1 Schnell", "description": "Fast FLUX generation"},
            {"id": "black-forest-labs/FLUX.1.1-pro", "name": "FLUX 1.1 Pro", "description": "FLUX Pro model"},
            {"id": "stabilityai/stable-diffusion-xl-base-1.0", "name": "SDXL", "description": "Stable Diffusion XL"},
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

        payload: dict = {
            "model": model,
            "prompt": request.prompt,
            "width": request.width,
            "height": request.height,
            "n": request.num_images,
            "steps": request.num_steps,
            "response_format": "url",
        }
        if request.negative_prompt:
            payload["negative_prompt"] = request.negative_prompt
        if request.seed is not None:
            payload["seed"] = request.seed

        try:
            resp = await client.post("/images/generations", json=payload)
            resp.raise_for_status()
            data = resp.json()

            image_urls = [item["url"] for item in data.get("data", []) if "url" in item]
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_urls=image_urls,
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )
