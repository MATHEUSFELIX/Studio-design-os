"""Google Imagen / Gemini image generation provider.

Supports two generation paths depending on which models the API key has access to:

  1. Imagen models (imagen-4.0-*, imagen-3.0-*):
       POST /v1beta/models/{model}:predict?key=…
       { "instances": [{"prompt": "…"}], "parameters": {"sampleCount": N} }
       Response: predictions[].bytesBase64Encoded

  2. Gemini native-image models (gemini-*-image*, gemini-*-image-preview):
       POST /v1beta/models/{model}:generateContent?key=…
       { "contents": […], "generationConfig": {"responseModalities": ["image","text"]} }
       Response: candidates[].content.parts[].inlineData.data (base64)

health_check() probes the /models list and returns True only when at
least one supported image-generation model is actually available for
this API key — so a plain AI Studio key without Imagen access won't
accidentally be picked over a working DALL-E key.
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

# Imagen models → use :predict endpoint
_IMAGEN_MODELS = [
    "imagen-4.0-generate-001",
    "imagen-4.0-fast-generate-001",
    "imagen-4.0-ultra-generate-001",
    "imagen-3.0-generate-002",
    "imagen-3.0-fast-generate-001",
]

# Gemini models that support image output → use generateContent
_GEMINI_IMAGE_MODELS = [
    "gemini-3.1-flash-image-preview",
    "gemini-3-pro-image-preview",
    "gemini-3.1-flash-lite-preview",
    "gemini-2.5-flash-image",
    "gemini-2.0-flash-preview-image-generation",
    "gemini-2.0-flash-exp",
]

# All models checked for health
_ALL_SUPPORTED = set(_IMAGEN_MODELS + _GEMINI_IMAGE_MODELS)

# Substrings that indicate a model can generate images
_IMAGE_MODEL_HINTS = ("imagen", "-image", "image-generation", "image-preview")


def _looks_like_image_model(name: str) -> bool:
    return any(h in name.lower() for h in _IMAGE_MODEL_HINTS)


class GoogleImagenProvider(ImageProvider):
    provider_id = "google_imagen"
    display_name = "Google Imagen / Gemini Image"
    is_local = False
    capabilities = [ModelCapability.IMAGE_GENERATION, ModelCapability.IMAGE_EDIT]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://generativelanguage.googleapis.com/v1beta"
        self._default_model: str = ""   # resolved at health-check time
        self._client: httpx.AsyncClient | None = None
        self._available_models: set[str] = set()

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
        # Reset so health_check re-probes on next call
        self._available_models = set()

    async def health_check(self) -> bool:
        """
        Returns True only when the API key is valid AND at least one supported
        image-generation model is accessible for this account.
        """
        if not self._api_key:
            return False
        client = self._get_client()
        try:
            resp = await client.get(f"/models?key={self._api_key}", timeout=10.0)
            if resp.status_code != 200:
                return False
            all_names = {m.get("name", "").split("/")[-1] for m in resp.json().get("models", [])}
            self._available_models = all_names
            # Check if any supported model is in the account's model list
            image_capable = {n for n in all_names if _looks_like_image_model(n)}
            if not image_capable:
                return False
            # Pick a good default if not explicitly set
            if not self._default_model:
                for preferred in _IMAGEN_MODELS + _GEMINI_IMAGE_MODELS:
                    if preferred in image_capable:
                        self._default_model = preferred
                        break
                if not self._default_model:
                    self._default_model = next(iter(image_capable))
            return True
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        if not self._available_models:
            await self.health_check()
        return [
            {"id": n, "name": n, "description": "Google image generation model"}
            for n in sorted(self._available_models)
            if _looks_like_image_model(n)
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=120.0)

    # ── Generation ──────────────────────────────────────────────────────────

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        # Ensure model list is populated
        if not self._available_models:
            if not await self.health_check():
                return ImageGenerationResult(
                    success=False, provider_id=self.provider_id, model="",
                    error="No image-generation model available for this API key.",
                )

        # ── img2img: reference image provided ─────────────────────────────────
        # Imagen :predict doesn't accept reference images — route to a Gemini
        # multimodal model that takes image + text → image.
        if request.reference_image_bytes:
            return await self._generate_with_reference(request)

        model = request.model or self._default_model
        if not model:
            model = self._default_model

        # Route to correct endpoint
        if any(model.startswith(m.split("-00")[0].split("-00")[0]) for m in _IMAGEN_MODELS) or "imagen" in model.lower():
            return await self._generate_imagen(model, request)
        else:
            return await self._generate_gemini(model, request)

    async def _generate_with_reference(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """
        img2img using Gemini multimodal: sends the reference image + capture-config
        prompt so the model keeps person/outfit identical and only changes the shot.
        Falls back to Imagen text-to-image if no Gemini image model is available.
        """
        # Pick best available Gemini image model (supports image input)
        preferred = [
            "gemini-2.5-flash-image",
            "gemini-3.1-flash-image-preview",
            "gemini-3-pro-image-preview",
        ]
        gemini_model = next((m for m in preferred if m in self._available_models), None)

        if not gemini_model:
            # No multimodal image model available — fall back to text-only
            model = request.model or self._default_model
            return await self._generate_imagen(model, request)

        # ── Structured prompt: separate WHAT TO CHANGE from WHAT TO KEEP ────────
        # Mixing both in a single paragraph confuses the model and it defaults to
        # reproducing the reference unchanged.  Using explicit sections forces it
        # to actually apply the capture change.
        edit_prompt = (
            f"NEW PHOTOGRAPH REQUIRED — different from the reference.\n\n"
            f"PHOTOGRAPHY CHANGE TO APPLY:\n{request.prompt}\n\n"
            f"WHAT MUST STAY IDENTICAL (do not change any of these):\n"
            f"- The exact same person: same face, age, hair color/cut, skin tone, expression\n"
            f"- The exact same outfit: same garment type, color, fabric, cut, fit, every detail\n"
            f"- Same overall fashion editorial quality\n\n"
            f"OUTPUT: A high-quality fashion photo that looks like it was taken during the same "
            f"photoshoot session but with the camera setup described above."
        )

        b64_image = base64.b64encode(request.reference_image_bytes).decode()
        payload = {
            "contents": [{
                "parts": [
                    {"inlineData": {"mimeType": "image/png", "data": b64_image}},
                    {"text": edit_prompt},
                ]
            }],
            "generationConfig": {"responseModalities": ["image", "text"]},
        }

        client = self._get_client()
        try:
            resp = await client.post(
                f"/models/{gemini_model}:generateContent?key={self._api_key}",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

            image_data: list[bytes] = []
            for candidate in data.get("candidates", []):
                for part in candidate.get("content", {}).get("parts", []):
                    if "inlineData" in part:
                        image_data.append(base64.b64decode(part["inlineData"]["data"]))

            if not image_data:
                return ImageGenerationResult(
                    success=False, provider_id=self.provider_id, model=gemini_model,
                    error=f"No image in response. Raw: {str(data)[:200]}",
                )
            return ImageGenerationResult(
                success=True, provider_id=self.provider_id, model=gemini_model,
                image_data=image_data,
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=gemini_model, error=str(e),
            )

    async def _generate_imagen(self, model: str, request: ImageGenerationRequest) -> ImageGenerationResult:
        """Use :predict endpoint for Imagen models."""
        client = self._get_client()
        payload: dict = {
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
            image_data = [
                base64.b64decode(pred["bytesBase64Encoded"])
                for pred in data.get("predictions", [])
                if "bytesBase64Encoded" in pred
            ]
            if not image_data:
                return ImageGenerationResult(
                    success=False, provider_id=self.provider_id, model=model,
                    error=f"No image in Imagen response. Raw: {str(data)[:200]}",
                )
            return ImageGenerationResult(
                success=True, provider_id=self.provider_id, model=model,
                image_data=image_data,
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def _generate_gemini(self, model: str, request: ImageGenerationRequest) -> ImageGenerationResult:
        """Use generateContent with responseModalities for Gemini image models."""
        client = self._get_client()
        text = request.prompt
        if request.negative_prompt:
            text += f"\n\nAvoid: {request.negative_prompt}"

        payload = {
            "contents": [{"parts": [{"text": text}]}],
            "generationConfig": {
                "responseModalities": ["image", "text"],
            },
        }
        try:
            resp = await client.post(
                f"/models/{model}:generateContent?key={self._api_key}",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()
            image_data: list[bytes] = []
            for candidate in data.get("candidates", []):
                for part in candidate.get("content", {}).get("parts", []):
                    if "inlineData" in part:
                        image_data.append(base64.b64decode(part["inlineData"]["data"]))
            if not image_data:
                return ImageGenerationResult(
                    success=False, provider_id=self.provider_id, model=model,
                    error=f"No image in Gemini response. Raw: {str(data)[:200]}",
                )
            return ImageGenerationResult(
                success=True, provider_id=self.provider_id, model=model,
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
