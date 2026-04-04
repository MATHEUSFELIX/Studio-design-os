"""ComfyUI local image generation provider (WebSocket API)."""

import json
import uuid

import httpx

from app.providers.base import (
    ImageProvider,
    ImageGenerationRequest,
    ImageGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class ComfyUIProvider(ImageProvider):
    provider_id = "comfyui"
    display_name = "ComfyUI (Local)"
    is_local = True
    capabilities = [
        ModelCapability.IMAGE_GENERATION,
        ModelCapability.IMAGE_EDIT,
        ModelCapability.IMAGE_TO_IMAGE,
        ModelCapability.IMAGE_UPSCALE,
    ]

    def __init__(self):
        self._base_url: str = "http://localhost:8188"
        self._default_model: str = "sd_xl_base_1.0.safetensors"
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
            resp = await client.get("/system_stats")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        try:
            client = self._get_client()
            resp = await client.get("/object_info/CheckpointLoaderSimple")
            if resp.status_code == 200:
                data = resp.json()
                ckpts = data.get("CheckpointLoaderSimple", {}).get("input", {}).get("required", {}).get("ckpt_name", [[]])[0]
                return [{"id": c, "name": c, "description": "Local checkpoint"} for c in ckpts]
        except Exception:
            pass
        return [{"id": self._default_model, "name": self._default_model, "description": "Default checkpoint"}]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=600.0)

    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()
        client_id = str(uuid.uuid4())

        workflow = self._build_txt2img_workflow(request, model)

        try:
            resp = await client.post("/prompt", json={"prompt": workflow, "client_id": client_id})
            resp.raise_for_status()
            data = resp.json()
            prompt_id = data["prompt_id"]

            # Poll for completion
            result = await self._poll_history(client, prompt_id)
            if result:
                images = await self._download_images(client, result)
                return ImageGenerationResult(
                    success=True,
                    provider_id=self.provider_id,
                    model=model,
                    image_data=images,
                    metadata={"prompt_id": prompt_id},
                )
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model,
                error="Generation timed out",
            )
        except Exception as e:
            return ImageGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def _poll_history(self, client: httpx.AsyncClient, prompt_id: str, max_wait: int = 600) -> dict | None:
        import asyncio
        elapsed = 0
        interval = 2.0
        while elapsed < max_wait:
            resp = await client.get(f"/history/{prompt_id}")
            if resp.status_code == 200:
                data = resp.json()
                if prompt_id in data:
                    return data[prompt_id]
            await asyncio.sleep(interval)
            elapsed += interval
            interval = min(interval * 1.2, 5.0)
        return None

    async def _download_images(self, client: httpx.AsyncClient, history: dict) -> list[bytes]:
        images = []
        outputs = history.get("outputs", {})
        for node_output in outputs.values():
            for img_info in node_output.get("images", []):
                filename = img_info["filename"]
                subfolder = img_info.get("subfolder", "")
                folder_type = img_info.get("type", "output")
                resp = await client.get(
                    "/view",
                    params={"filename": filename, "subfolder": subfolder, "type": folder_type},
                )
                if resp.status_code == 200:
                    images.append(resp.content)
        return images

    def _build_txt2img_workflow(self, request: ImageGenerationRequest, checkpoint: str) -> dict:
        """Build a standard txt2img ComfyUI workflow."""
        seed = request.seed if request.seed is not None else 42
        return {
            "1": {
                "class_type": "CheckpointLoaderSimple",
                "inputs": {"ckpt_name": checkpoint},
            },
            "2": {
                "class_type": "CLIPTextEncode",
                "inputs": {
                    "text": request.prompt,
                    "clip": ["1", 1],
                },
            },
            "3": {
                "class_type": "CLIPTextEncode",
                "inputs": {
                    "text": request.negative_prompt or "",
                    "clip": ["1", 1],
                },
            },
            "4": {
                "class_type": "EmptyLatentImage",
                "inputs": {
                    "width": request.width,
                    "height": request.height,
                    "batch_size": request.num_images,
                },
            },
            "5": {
                "class_type": "KSampler",
                "inputs": {
                    "model": ["1", 0],
                    "positive": ["2", 0],
                    "negative": ["3", 0],
                    "latent_image": ["4", 0],
                    "seed": seed,
                    "steps": request.num_steps,
                    "cfg": request.guidance_scale,
                    "sampler_name": "euler_ancestral",
                    "scheduler": "normal",
                    "denoise": 1.0,
                },
            },
            "6": {
                "class_type": "VAEDecode",
                "inputs": {
                    "samples": ["5", 0],
                    "vae": ["1", 2],
                },
            },
            "7": {
                "class_type": "SaveImage",
                "inputs": {
                    "images": ["6", 0],
                    "filename_prefix": "studio_os",
                },
            },
        }
