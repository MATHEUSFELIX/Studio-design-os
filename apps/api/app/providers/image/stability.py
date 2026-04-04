"""Stability AI image generation provider (Stable Diffusion API)."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class StabilityProvider(ImageProvider):
    provider_id = "stability"
    display_name = "Stability AI"
    is_local = False
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_EDIT,
        ModelCapability.IMAGE_TO_IMAGE,
        ModelCapability.IMAGE_UPSCALE,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api.stability.ai"
        self._default_model: str = "stable-diffusion-xl-1024-v1-0"
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        self._api_key = config.api_key
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Accept": "application/json",
            },
            timeout=120.0,
        )

    async def health_check(self) -> bool:
        if not self._api_key:
            return False
        try:
            client = self._get_client()
            resp = await client.get("/v1/engines/list")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {"id": "stable-diffusion-xl-1024-v1-0", "name": "SDXL 1.0", "description": "Stable Diffusion XL"},
            {"id": "stable-diffusion-v1-6", "name": "SD 1.6", "description": "Stable Diffusion 1.6"},
            {"id": "stable-image-core", "name": "Stable Image Core", "description": "Fast high-quality generation"},
            {"id": "stable-image-ultra", "name": "Stable Image Ultra", "description": "Highest quality"},
            {"id": "sd3-medium", "name": "SD3 Medium", "description": "Stable Diffusion 3 Medium"},
            {"id": "sd3-large", "name": "SD3 Large", "description": "Stable Diffusion 3 Large"},
            {"id": "sd3.5-large", "name": "SD3.5 Large", "description": "Stable Diffusion 3.5 Large"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={
                "Authorization": f"Bearer {self._api_key}",
                "Accept": "application/json",
            },
            timeout=120.0,
        )

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        # Use v2beta for newer models
        if model.startswith("sd3") or model.startswith("stable-image"):
            return await self._generate_v2(client, request, model)

        # v1 API for SDXL / SD 1.x
        payload = {
            "text_prompts": [
                {"text": request.prompt, "weight": 1.0},
            ],
            "cfg_scale": request.guidance_scale,
            "width": self._snap_size(request.width),
            "height": self._snap_size(request.height),
            "samples": request.num_images,
            "steps": request.num_steps,
        }
        if request.negative_prompt:
            payload["text_prompts"].append({"text": request.negative_prompt, "weight": -1.0})
        if request.seed is not None:
            payload["seed"] = request.seed
        if request.style:
            payload["style_preset"] = request.style

        try:
            resp = await client.post(
                f"/v1/generation/{model}/text-to-image",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

            import base64
            image_data = [base64.b64decode(a["base64"]) for a in data["artifacts"]]
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                image_data=image_data,
                metadata={"finish_reasons": [a.get("finishReason") for a in data["artifacts"]]},
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def _generate_v2(self, client: httpx.AsyncClient, request: ImageGenerationRequest, model: str) -> ImageGenerationResult:
        """Use Stability v2beta API for SD3+ and Stable Image models."""
        data = {
            "prompt": request.prompt,
            "output_format": "png",
        }
        if request.negative_prompt:
            data["negative_prompt"] = request.negative_prompt
        if request.seed is not None:
            data["seed"] = str(request.seed)

        endpoint = f"/v2beta/stable-image/generate/{model}"
        if model.startswith("sd3"):
            endpoint = "/v2beta/stable-image/generate/sd3"
            data["model"] = model

        try:
            resp = await client.post(endpoint, data=data)
            resp.raise_for_status()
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

    async def upscale(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        if not request.input_image_url:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="esrgan-v1-x2plus",
                error="input_image_url required for upscaling",
            )
        client = self._get_client()
        img_resp = await client.get(request.input_image_url)
        files = {"image": ("image.png", img_resp.content, "image/png")}

        try:
            resp = await client.post(
                "/v1/generation/esrgan-v1-x2plus/image-to-image/upscale",
                files=files,
                data={"width": request.width or 2048},
            )
            resp.raise_for_status()
            data = resp.json()
            import base64
            image_data = [base64.b64decode(a["base64"]) for a in data["artifacts"]]
            return ImageGenerationResult(
                success=True, provider_id=self.provider_id, model="esrgan-v1-x2plus",
                image_data=image_data,
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="esrgan-v1-x2plus", error=str(e),
            )

    @staticmethod
    def _snap_size(val: int) -> int:
        """Snap to nearest multiple of 64."""
        return max(128, min(2048, (val // 64) * 64))
