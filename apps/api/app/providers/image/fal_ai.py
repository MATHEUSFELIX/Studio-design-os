"""fal.ai image generation provider."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class FalAIProvider(ImageProvider):
    provider_id = "fal_ai"
    display_name = "fal.ai"
    is_local = False
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_EDIT,
        ModelCapability.IMAGE_UPSCALE,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://fal.run"
        self._default_model: str = "fal-ai/flux-pro/v1.1"
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        self._api_key = config.api_key
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            headers={"Authorization": f"Key {self._api_key}"},
            timeout=120.0,
        )

    async def health_check(self) -> bool:
        return bool(self._api_key)

    async def list_models(self) -> list[dict]:
        return [
            {"id": "fal-ai/flux-pro/v1.1", "name": "FLUX Pro 1.1", "description": "Latest FLUX Pro"},
            {"id": "fal-ai/flux-dev", "name": "FLUX Dev", "description": "FLUX Dev (open weights)"},
            {"id": "fal-ai/flux/schnell", "name": "FLUX Schnell", "description": "Fast FLUX generation"},
            {"id": "fal-ai/fast-sdxl", "name": "Fast SDXL", "description": "Optimized SDXL inference"},
            {"id": "fal-ai/stable-diffusion-v3-medium", "name": "SD3 Medium", "description": "Stable Diffusion 3"},
            {"id": "fal-ai/aura-sr", "name": "AuraSR", "description": "Image super-resolution"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            headers={"Authorization": f"Key {self._api_key}"},
            timeout=120.0,
        )

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        payload: dict = {
            "prompt": request.prompt,
            "image_size": {"width": request.width, "height": request.height},
            "num_images": request.num_images,
        }
        if request.negative_prompt:
            payload["negative_prompt"] = request.negative_prompt
        if request.guidance_scale:
            payload["guidance_scale"] = request.guidance_scale
        if request.num_steps:
            payload["num_inference_steps"] = request.num_steps
        if request.seed is not None:
            payload["seed"] = request.seed

        try:
            url = f"{self._base_url}/{model}"
            resp = await client.post(url, json=payload)
            resp.raise_for_status()
            data = resp.json()

            images = data.get("images", [])
            image_urls = [img["url"] for img in images if "url" in img]

            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_urls=image_urls,
                usage={"inference_time": data.get("timings", {}).get("inference", 0)},
                metadata={"seed": data.get("seed")},
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def upscale(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        if not request.input_image_url:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="fal-ai/aura-sr",
                error="input_image_url required",
            )
        client = self._get_client()
        payload = {"image_url": request.input_image_url}

        try:
            resp = await client.post(f"{self._base_url}/fal-ai/aura-sr", json=payload)
            resp.raise_for_status()
            data = resp.json()
            return ImageGenerationResult(
                success=True, provider_id=self.provider_id, model="fal-ai/aura-sr",
                image_urls=[data["image"]["url"]],
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="fal-ai/aura-sr", error=str(e),
            )
