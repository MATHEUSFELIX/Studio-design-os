"""Cohere text/LLM provider."""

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


class CohereProvider(TextProvider):
    provider_id = "cohere"
    display_name = "Cohere"
    is_local = False
    capabilities = [
        ModelCapability.TEXT_GENERATION,
        ModelCapability.TEXT_STREAMING,
        ModelCapability.EMBEDDINGS,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api.cohere.com/v2"
        self._default_model: str = "command-r-plus"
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
        return bool(self._api_key)

    async def list_models(self) -> list[dict]:
        return [
            {"id": "command-r-plus", "name": "Command R+", "description": "Most capable Cohere model"},
            {"id": "command-r", "name": "Command R", "description": "Balanced model"},
            {"id": "command-a", "name": "Command A", "description": "Latest generation"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=120.0,
        )

    async def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.extend(request.messages)

        payload: dict = {
            "model": model,
            "messages": messages,
        }
        if request.max_tokens:
            payload["max_tokens"] = request.max_tokens
        if request.temperature is not None:
            payload["temperature"] = request.temperature

        try:
            resp = await client.post("/chat", json=payload)
            resp.raise_for_status()
            data = resp.json()

            text = ""
            for block in data.get("message", {}).get("content", []):
                if block.get("type") == "text":
                    text += block["text"]

            return TextGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                text=text,
                usage=data.get("usage", {}),
                finish_reason=data.get("finish_reason", "COMPLETE"),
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

        async with client.stream("POST", "/chat", json=payload) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    if data.get("type") == "content-delta":
                        delta = data.get("delta", {}).get("message", {}).get("content", {})
                        if delta.get("text"):
                            yield delta["text"]

    async def generate_embeddings(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        embed_model = model or "embed-v4.0"
        client = self._get_client()

        resp = await client.post("/embed", json={
            "model": embed_model,
            "texts": texts,
            "input_type": "search_document",
            "embedding_types": ["float"],
        })
        resp.raise_for_status()
        data = resp.json()
        return data["embeddings"]["float"]
