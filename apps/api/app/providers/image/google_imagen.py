"""Google Imagen image generation provider."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class GoogleImagenProvider(ImageProvider):
    provider_id = "google_imagen"
    display_name = "Google Imagen"
    is_local = False
    capabilities = [ModelCapability.IMAGE_GENERATION, ModelCapability.IMAGE_EDIT]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://generativelanguage.googleapis.com/v1beta"
        self._default_model: str = "imagen-3.0-generate-002"
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        self._api_key = config.api_key
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=120.0,
        )

    async def health_check(self) -> bool:
        return bool(self._api_key)

    async def list_models(self) -> list[dict]:
        return [
            {"id": "imagen-3.0-generate-002", "name": "Imagen 3", "description": "Latest Google Imagen model"},
            {"id": "imagen-3.0-fast-generate-001", "name": "Imagen 3 Fast", "description": "Faster Imagen variant"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=120.0)

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        payload = {
            "instances": [{"prompt": request.prompt}],
            "parameters": {
                "sampleCount": request.num_images,
                "aspectRatio": self._get_aspect_ratio(request.width, request.height),
            },
        }
        if request.negative_prompt:
            payload["parameters"]["negativePrompt"] = request.negative_prompt
        if request.seed is not None:
            payload["parameters"]["seed"] = request.seed

        try:
            resp = await client.post(
                f"/models/{model}:predict?key={self._api_key}",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

            import base64
            image_data = [
                base64.b64decode(pred["bytesBase64Encoded"])
                for pred in data.get("predictions", [])
                if "bytesBase64Encoded" in pred
            ]

            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_data=image_data,
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    @staticmethod
    def _get_aspect_ratio(width: int, height: int) -> str:
        ratio = width / height if height else 1
        if ratio > 1.6:
            return "16:9"
        elif ratio > 1.2:
            return "4:3"
        elif ratio < 0.625:
            return "9:16"
        elif ratio < 0.83:
            return "3:4"
        return "1:1"
