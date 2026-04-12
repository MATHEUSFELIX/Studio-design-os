"""Google Imagen / Gemini image generation provider.

Uses the Gemini generateContent endpoint with responseModalities=["image"]
(gemini-2.0-flash-preview-image-generation or gemini-2.0-flash-exp).
This works with a standard Google AI Studio API key.

NOTE: The old `:predict` endpoint for imagen-3.0-generate-002 requires
Vertex AI service-account credentials and returns 404 with API keys.
"""

import base64
import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)

# Models that support image generation via generateContent
_GEMINI_IMAGE_MODELS = [
    "gemini-2.0-flash-preview-image-generation",
    "gemini-2.0-flash-exp",
    "gemini-2.0-flash",
]


class GoogleImagenProvider(ImageProvider):
    provider_id = "google_imagen"
    display_name = "Google Gemini (image gen)"
    is_local = False
    capabilities = [ModelCapability.IMAGE_GENERATION, ModelCapability.IMAGE_EDIT]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://generativelanguage.googleapis.com/v1beta"
        self._default_model: str = "gemini-2.0-flash-preview-image-generation"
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
        """
        Returns True only if the API key is valid AND at least one image-generation
        capable Gemini model is available for this account.
        A standard Google AI Studio key may not have access to image-gen models.
        """
        if not self._api_key:
            return False
        client = self._get_client()
        try:
            resp = await client.get(f"/models?key={self._api_key}", timeout=10.0)
            if resp.status_code != 200:
                return False
            available = {
                m.get("name", "").split("/")[-1]
                for m in resp.json().get("models", [])
            }
            return bool(available & set(_GEMINI_IMAGE_MODELS))
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {
                "id": "gemini-2.0-flash-preview-image-generation",
                "name": "Gemini 2.0 Flash Image Gen",
                "description": "Gemini image generation via generateContent (API key)",
            },
            {
                "id": "gemini-2.0-flash-exp",
                "name": "Gemini 2.0 Flash Exp",
                "description": "Experimental Gemini with image output",
            },
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=120.0)

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        # Build a text prompt (optionally include style hints)
        text = request.prompt
        if request.negative_prompt:
            text += f"\n\nAvoid: {request.negative_prompt}"

        payload = {
            "contents": [{"parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["image", "text"],
            },
        }

        tried = [model]
        models_to_try = [model] + [m for m in _GEMINI_IMAGE_MODELS if m != model]

        for attempt_model in models_to_try:
            try:
                resp = await client.post(
                    f"/models/{attempt_model}:generateContent?key={self._api_key}",
                    json=payload,
                )
                if resp.status_code == 404 and attempt_model != models_to_try[-1]:
                    # Model not found — try next
                    tried.append(attempt_model)
                    continue

                resp.raise_for_status()
                data = resp.json()

                image_data: list[bytes] = []
                for candidate in data.get("candidates", []):
                    for part in candidate.get("content", {}).get("parts", []):
                        if "inlineData" in part:
                            image_data.append(
                                base64.b64decode(part["inlineData"]["data"])
                            )

                if not image_data:
                    # Some models return text only on first call — treat as error
                    return ImageGenerationResult(
                        success=False,
                        provider_id=self.provider_id,
                        model=attempt_model,
                        error=f"No image in response from {attempt_model}. "
                              "Check that image generation is enabled for this model.",
                    )

                return ImageGenerationResult(
                    success=True,
                    provider_id=self.provider_id,
                    model=attempt_model,
                    image_data=image_data,
                )
            except Exception as e:
                err = str(e)
                if "404" in err and attempt_model != models_to_try[-1]:
                    tried.append(attempt_model)
                    continue
                return ImageGenerationResult(
                    success=False,
                    provider_id=self.provider_id,
                    model=attempt_model,
                    error=err,
                )

        return ImageGenerationResult(
            success=False,
            provider_id=self.provider_id,
            model=model,
            error=f"None of the Gemini image models responded successfully: {tried}",
        )
