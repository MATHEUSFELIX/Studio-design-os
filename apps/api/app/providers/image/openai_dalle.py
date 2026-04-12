"""OpenAI DALL-E / GPT-4o image generation provider."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class OpenAIDalleProvider(ImageProvider):
    provider_id = "openai_dalle"
    display_name = "OpenAI DALL-E"
    is_local = False
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_EDIT,
        ModelCapability.IMAGE_VARIATION,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api.openai.com/v1"
        self._default_model: str = "dall-e-3"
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
            client = self._client or httpx.AsyncClient(
                base_url=self._base_url,
                headers={"Authorization": f"Bearer {self._api_key}"},
                timeout=10.0,
            )
            resp = await client.get("/models")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {"id": "dall-e-3", "name": "DALL-E 3", "description": "Latest DALL-E model with high quality"},
            {"id": "dall-e-2", "name": "DALL-E 2", "description": "Previous generation, faster"},
            {"id": "gpt-image-1", "name": "GPT Image 1", "description": "GPT-4o native image generation"},
        ]

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """
        If reference_image_bytes is provided, use the image-edit endpoint (gpt-image-1)
        so the output preserves the person/outfit and only changes the capture setup.
        Otherwise fall back to standard DALL-E 3 text-to-image.
        """
        if request.reference_image_bytes:
            return await self._edit_with_reference(request)

        model = request.model or self._default_model
        client = self._get_client()
        size = self._map_size(request.width, request.height, model)

        payload: dict = {
            "model": model,
            "prompt": request.prompt,
            "n": request.num_images,
            "size": size,
            "response_format": "url",
        }
        if model == "dall-e-3" and request.style:
            payload["style"] = request.style
        if model == "dall-e-3":
            payload["quality"] = request.extra_params.get("quality", "standard")

        try:
            resp = await client.post("/images/generations", json=payload)
            resp.raise_for_status()
            data = resp.json()
            image_urls = [item["url"] for item in data["data"]]
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_urls=image_urls,
                usage={"prompt_tokens": 0},
                metadata={"revised_prompt": data["data"][0].get("revised_prompt", "")},
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def _edit_with_reference(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        """
        Use the OpenAI image-edit endpoint (gpt-image-1) with the reference image
        so the model keeps the person and outfit identical, changing only the
        photography setup described in the prompt.

        Falls back to DALL-E 3 text-to-image with a strongly-worded prompt if
        gpt-image-1 is not available on this key.
        """
        client = self._get_client()

        edit_prompt = (
            "You are a professional fashion photographer. "
            "The reference image shows a model wearing a specific outfit. "
            "Generate a new photograph of THE SAME PERSON wearing THE EXACT SAME OUTFIT "
            "(identical clothing, colors, fabric, cut, accessories — do not change anything about the outfit or model appearance). "
            f"Only change the photography setup as follows: {request.prompt}. "
            "The result must look like a different shot taken during the same photoshoot, "
            "same model, same clothes, different angle/lighting/background as specified."
        )

        # ── Try gpt-image-1 edit endpoint ─────────────────────────────────────
        files = {
            "image[]": ("reference.png", request.reference_image_bytes, "image/png"),
        }
        form_data = {
            "model": "gpt-image-1",
            "prompt": edit_prompt,
            "n": "1",
            "size": "1024x1024",
        }

        try:
            resp = await client.post("/images/edits", data=form_data, files=files)
            if resp.status_code == 200:
                data = resp.json()
                items = data.get("data", [])
                if items:
                    # gpt-image-1 returns b64_json by default
                    import base64 as _b64
                    if "b64_json" in items[0]:
                        img_bytes = _b64.b64decode(items[0]["b64_json"])
                        return ImageGenerationResult(
                            success=True,
                            provider_id=self.provider_id,
                            model="gpt-image-1",
                            image_data=[img_bytes],
                        )
                    elif "url" in items[0]:
                        return ImageGenerationResult(
                            success=True,
                            provider_id=self.provider_id,
                            model="gpt-image-1",
                            image_urls=[items[0]["url"]],
                        )
        except Exception:
            pass  # Fall through to DALL-E 3

        # ── Fallback: DALL-E 3 text-to-image with reference-aware prompt ──────
        # We can't send the image, so we craft a very detailed prompt that
        # instructs DALL-E to reproduce the same scene.
        dalle3_prompt = (
            "Professional fashion editorial photograph. "
            f"{request.prompt}. "
            "The model and outfit must look identical to the reference: same person, "
            "same hair, same clothing style, same colors. "
            "High-end fashion magazine quality, sharp focus, studio lighting."
        )
        model = self._default_model if self._default_model != "gpt-image-1" else "dall-e-3"
        size = self._map_size(request.width, request.height, model)
        payload = {
            "model": model,
            "prompt": dalle3_prompt,
            "n": 1,
            "size": size,
            "response_format": "url",
        }
        if model == "dall-e-3":
            payload["quality"] = request.extra_params.get("quality", "hd")

        try:
            resp = await client.post("/images/generations", json=payload)
            resp.raise_for_status()
            data = resp.json()
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_urls=[item["url"] for item in data["data"]],
                metadata={"revised_prompt": data["data"][0].get("revised_prompt", "")},
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=120.0,
        )

    async def edit_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        if not request.input_image_url:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="dall-e-2",
                error="input_image_url required for editing",
            )

        client = self._get_client()
        img_resp = await client.get(request.input_image_url)
        files = {"image": ("image.png", img_resp.content, "image/png")}
        data = {
            "prompt": request.prompt,
            "n": str(request.num_images),
            "size": "1024x1024",
        }

        try:
            resp = await client.post("/images/edits", data=data, files=files)
            resp.raise_for_status()
            result = resp.json()
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model="dall-e-2",
                image_urls=[item["url"] for item in result["data"]],
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="dall-e-2", error=str(e),
            )

    async def create_variation(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        if not request.input_image_url:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="dall-e-2",
                error="input_image_url required for variations",
            )

        client = self._get_client()

        img_resp = await client.get(request.input_image_url)
        files = {"image": ("image.png", img_resp.content, "image/png")}
        data = {"n": str(request.num_images), "size": "1024x1024"}

        try:
            resp = await client.post("/images/variations", data=data, files=files)
            resp.raise_for_status()
            result = resp.json()
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model="dall-e-2",
                image_urls=[item["url"] for item in result["data"]],
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="dall-e-2", error=str(e),
            )

    @staticmethod
    def _map_size(width: int, height: int, model: str) -> str:
        if model == "dall-e-3":
            if width > height:
                return "1792x1024"
            elif height > width:
                return "1024x1792"
            return "1024x1024"
        # dall-e-2
        if width <= 256:
            return "256x256"
        if width <= 512:
            return "512x512"
        return "1024x1024"
