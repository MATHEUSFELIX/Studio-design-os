"""Ollama local LLM provider."""

import json
from collections.abc import AsyncIterator

import httpx

from app.providers.base import (
    TextProvider,
    TextGenerationRequest,
    TextGenerationResult,
    ModelCapability,
    ProviderConfig,
)


class OllamaProvider(TextProvider):
    provider_id = "ollama"
    display_name = "Ollama (Local)"
    is_local = True
    capabilities = [
        ModelCapability.TEXT_GENERATION,
        ModelCapability.TEXT_STREAMING,
        ModelCapability.VISION,
        ModelCapability.EMBEDDINGS,
    ]

    def __init__(self):
        self._base_url: str = "http://localhost:11434"
        self._default_model: str = "llama3.1"
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=300.0,
        )

    async def health_check(self) -> bool:
        try:
            client = self._get_client()
            resp = await client.get("/api/tags")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        try:
            client = self._get_client()
            resp = await client.get("/api/tags")
            if resp.status_code == 200:
                data = resp.json()
                return [
                    {
                        "id": m["name"],
                        "name": m["name"],
                        "description": f"Size: {m.get('size', 'unknown')}",
                    }
                    for m in data.get("models", [])
                ]
        except Exception:
            pass
        return [{"id": self._default_model, "name": self._default_model, "description": "Default model"}]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=300.0)

    async def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        # Use OpenAI-compatible endpoint
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.extend(request.messages)

        payload: dict = {
            "model": model,
            "messages": messages,
            "stream": False,
        }
        if request.temperature is not None:
            payload["options"] = payload.get("options", {})
            payload["options"]["temperature"] = request.temperature

        try:
            resp = await client.post("/api/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()

            return TextGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                text=data.get("message", {}).get("content", ""),
                usage={
                    "prompt_eval_count": data.get("prompt_eval_count", 0),
                    "eval_count": data.get("eval_count", 0),
                    "total_duration": data.get("total_duration", 0),
                },
                finish_reason="stop",
            )
        except Exception as e:
            return TextGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def generate_stream(self, request: TextGenerationRequest) -> AsyncIterator[str]:
        model = request.model or self._default_model
        client = self._get_client()

        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.extend(request.messages)

        payload: dict = {
            "model": model,
            "messages": messages,
            "stream": True,
        }

        async with client.stream("POST", "/api/chat", json=payload) as resp:
            async for line in resp.aiter_lines():
                if line.strip():
                    data = json.loads(line)
                    content = data.get("message", {}).get("content", "")
                    if content:
                        yield content

    async def generate_embeddings(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        embed_model = model or "nomic-embed-text"
        client = self._get_client()

        results = []
        for text in texts:
            resp = await client.post("/api/embed", json={
                "model": embed_model,
                "input": text,
            })
            resp.raise_for_status()
            data = resp.json()
            results.append(data["embeddings"][0])
        return results
