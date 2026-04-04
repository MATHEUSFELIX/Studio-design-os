"""Replicate image generation provider (hosts FLUX, SD, etc.)."""

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class ReplicateProvider(ImageProvider):
    provider_id = "replicate"
    display_name = "Replicate"
    is_local = False
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_EDIT,
        ModelCapability.IMAGE_TO_IMAGE,
        ModelCapability.IMAGE_UPSCALE,
    ]

    # Popular model version mappings
    MODEL_VERSIONS = {
        "flux-pro": "black-forest-labs/flux-pro",
        "flux-dev": "black-forest-labs/flux-dev",
        "flux-schnell": "black-forest-labs/flux-schnell",
        "sdxl": "stability-ai/sdxl:7762fd07cf82c948538e41f63f77d685e02b063e37e496e96eefd46c929f9bdc",
        "real-esrgan": "nightmareai/real-esrgan:f121d640bd286e1fdc67f9799164c1d5be36ff74576ee11c803ae5b665dd46aa",
    }

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api.replicate.com/v1"
        self._default_model: str = "flux-pro"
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
            timeout=300.0,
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
            {"id": "flux-pro", "name": "FLUX Pro", "description": "Black Forest Labs FLUX Pro"},
            {"id": "flux-dev", "name": "FLUX Dev", "description": "Black Forest Labs FLUX Dev (open)"},
            {"id": "flux-schnell", "name": "FLUX Schnell", "description": "Fast FLUX variant"},
            {"id": "sdxl", "name": "SDXL", "description": "Stable Diffusion XL on Replicate"},
            {"id": "real-esrgan", "name": "Real-ESRGAN", "description": "Image upscaling"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=300.0,
        )

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model_key = request.model or self._default_model
        model_ref = self.MODEL_VERSIONS.get(model_key, model_key)
        client = self._get_client()

        input_params: dict = {
            "prompt": request.prompt,
        }
        if request.negative_prompt:
            input_params["negative_prompt"] = request.negative_prompt
        if request.width:
            input_params["width"] = request.width
        if request.height:
            input_params["height"] = request.height
        if request.guidance_scale:
            input_params["guidance_scale"] = request.guidance_scale
        if request.num_steps:
            input_params["num_inference_steps"] = request.num_steps
        if request.seed is not None:
            input_params["seed"] = request.seed

        # Use official models API for BFL models
        if "/" in model_ref and ":" not in model_ref:
            payload = {"input": input_params}
            endpoint = f"/models/{model_ref}/predictions"
        else:
            payload = {"version": model_ref.split(":")[-1] if ":" in model_ref else model_ref, "input": input_params}
            endpoint = "/predictions"

        try:
            resp = await client.post(endpoint, json=payload)
            resp.raise_for_status()
            prediction = resp.json()

            # Poll for completion
            result = await self._poll_prediction(client, prediction["id"])
            if result.get("status") == "succeeded":
                output = result.get("output", [])
                urls = output if isinstance(output, list) else [output]
                return ImageGenerationResult(
                    success=True,
                    provider_id=self.provider_id,
                    model=model_key,
                    image_urls=[str(u) for u in urls],
                    metadata={"prediction_id": prediction["id"]},
                )
            else:
                return ImageGenerationResult(
                    success=False, provider_id=self.provider_id, model=model_key,
                    error=result.get("error", "Prediction failed"),
                )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model_key, error=str(e),
            )

    async def upscale(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        if not request.input_image_url:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="real-esrgan",
                error="input_image_url required",
            )
        client = self._get_client()
        version = self.MODEL_VERSIONS["real-esrgan"].split(":")[-1]
        payload = {
            "version": version,
            "input": {
                "image": request.input_image_url,
                "scale": request.extra_params.get("scale", 4),
            },
        }
        try:
            resp = await client.post("/predictions", json=payload)
            resp.raise_for_status()
            prediction = resp.json()
            result = await self._poll_prediction(client, prediction["id"])
            if result.get("status") == "succeeded":
                output = result["output"]
                urls = output if isinstance(output, list) else [output]
                return ImageGenerationResult(
                    success=True, provider_id=self.provider_id, model="real-esrgan",
                    image_urls=[str(u) for u in urls],
                )
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="real-esrgan",
                error=result.get("error", "Failed"),
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model="real-esrgan", error=str(e),
            )

    async def _poll_prediction(self, client: httpx.AsyncClient, prediction_id: str, max_wait: int = 300) -> dict:
        import asyncio
        url = f"/predictions/{prediction_id}"
        elapsed = 0
        interval = 1.0
        while elapsed < max_wait:
            resp = await client.get(url)
            data = resp.json()
            if data["status"] in ("succeeded", "failed", "canceled"):
                return data
            await asyncio.sleep(interval)
            elapsed += interval
            interval = min(interval * 1.5, 5.0)
        return {"status": "failed", "error": "Polling timeout"}
