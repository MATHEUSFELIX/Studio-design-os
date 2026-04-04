"""AUTOMATIC1111 Stable Diffusion WebUI local image generation provider."""

import base64

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class Automatic1111Provider(ImageProvider):
    provider_id = "automatic1111"
    display_name = "AUTOMATIC1111 WebUI (Local)"
    is_local = True
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_TO_IMAGE,
        ModelCapability.IMAGE_UPSCALE,
    ]

    def __init__(self):
        self._base_url: str = "http://localhost:7860"
        self._default_model: str = ""
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=600.0,
        )

    async def health_check(self) -> bool:
        try:
            client = self._get_client()
            resp = await client.get("/sdapi/v1/sd-models")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        try:
            client = self._get_client()
            resp = await client.get("/sdapi/v1/sd-models")
            if resp.status_code == 200:
                data = resp.json()
                return [
                    {"id": m["model_name"], "name": m["model_name"], "description": m.get("filename", "")}
                    for m in data
                ]
        except Exception:
            pass
        return []

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=600.0)

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        # Switch model if specified
        if model:
            try:
                await client.post("/sdapi/v1/options", json={"sd_model_checkpoint": model})
            except Exception:
                pass

        payload: dict = {
            "prompt": request.prompt,
            "negative_prompt": request.negative_prompt or "",
            "width": request.width,
            "height": request.height,
            "steps": request.num_steps,
            "cfg_scale": request.guidance_scale,
            "batch_size": request.num_images,
            "sampler_name": request.extra_params.get("sampler", "Euler a"),
        }
        if request.seed is not None:
            payload["seed"] = request.seed

        try:
            resp = await client.post("/sdapi/v1/txt2img", json=payload)
            resp.raise_for_status()
            data = resp.json()

            image_data = [base64.b64decode(img) for img in data.get("images", [])]
            return ImageGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model or "current",
                image_data=image_data,
                metadata={"info": data.get("info", "")},
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model or "current", error=str(e),
            )

    async def upscale(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        if not request.input_image_url:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="upscale",
                error="input_image_url required",
            )
        client = self._get_client()

        # Download the input image
        img_resp = await client.get(request.input_image_url)
        img_b64 = base64.b64encode(img_resp.content).decode()

        payload = {
            "resize_mode": 0,
            "upscaling_resize": request.extra_params.get("scale", 2),
            "upscaler_1": request.extra_params.get("upscaler", "R-ESRGAN 4x+"),
            "image": img_b64,
        }

        try:
            resp = await client.post("/sdapi/v1/extra-single-image", json=payload)
            resp.raise_for_status()
            data = resp.json()
            image_data = [base64.b64decode(data["image"])]
            return ImageGenerationResult(
                success=True, provider_id=self.provider_id, model="upscale",
                image_data=image_data,
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="upscale", error=str(e),
            )
