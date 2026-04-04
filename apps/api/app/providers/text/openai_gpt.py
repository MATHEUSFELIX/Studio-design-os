"""OpenAI GPT text/LLM provider."""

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


class OpenAITextProvider(TextProvider):
    """OpenAI-compatible text provider. Works with OpenAI, DeepSeek, xAI, Together, Groq, etc."""

    provider_id = "openai_text"
    display_name = "OpenAI GPT"
    is_local = False
    capabilities = [
        ModelCapability.TEXT_GENERATION,
        ModelCapability.TEXT_STREAMING,
        ModelCapability.VISION,
        ModelCapability.EMBEDDINGS,
    ]

    def __init__(self, provider_id: str = "openai_text", display_name: str = "OpenAI GPT",
                 base_url: str = "https://api.openai.com/v1",
                 default_model: str = "gpt-4o"):
        self.provider_id = provider_id
        self.display_name = display_name
        self._api_key: str = ""
        self._base_url: str = base_url
        self._default_model: str = default_model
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
            client = self._get_client()
            resp = await client.get("/models")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        try:
            client = self._get_client()
            resp = await client.get("/models")
            if resp.status_code == 200:
                data = resp.json()
                return [
                    {"id": m["id"], "name": m["id"], "description": m.get("owned_by", "")}
                    for m in data.get("data", [])
                ]
        except Exception:
            pass
        return [
            {"id": "gpt-4o", "name": "GPT-4o", "description": "Latest multimodal"},
            {"id": "gpt-4.1", "name": "GPT-4.1", "description": "Latest GPT-4"},
            {"id": "gpt-4o-mini", "name": "GPT-4o Mini", "description": "Fast and cheap"},
            {"id": "o3", "name": "o3", "description": "Reasoning model"},
            {"id": "o4-mini", "name": "o4-mini", "description": "Fast reasoning"},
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

        messages = self._build_messages(request)
        payload: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": request.max_tokens,
        }
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.top_p is not None:
            payload["top_p"] = request.top_p
        if request.stop_sequences:
            payload["stop"] = request.stop_sequences

        try:
            resp = await client.post("/chat/completions", json=payload)
            resp.raise_for_status()
            data = resp.json()

            choice = data["choices"][0]
            return TextGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                text=choice["message"]["content"] or "",
                usage=data.get("usage", {}),
                finish_reason=choice.get("finish_reason", "stop"),
            )
        except Exception as e:
            return TextGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def generate_stream(self, request: TextGenerationRequest) -> AsyncIterator[str]:
        model = request.model or self._default_model
        client = self._get_client()

        messages = self._build_messages(request)
        payload: dict = {
            "model": model,
            "messages": messages,
            "max_tokens": request.max_tokens,
            "stream": True,
        }
        if request.temperature is not None:
            payload["temperature"] = request.temperature

        async with client.stream("POST", "/chat/completions", json=payload) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: ") and line.strip() != "data: [DONE]":
                    data = json.loads(line[6:])
                    delta = data["choices"][0].get("delta", {})
                    content = delta.get("content")
                    if content:
                        yield content

    async def generate_embeddings(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        embed_model = model or "text-embedding-3-small"
        client = self._get_client()

        resp = await client.post("/embeddings", json={
            "model": embed_model,
            "input": texts,
        })
        resp.raise_for_status()
        data = resp.json()
        return [item["embedding"] for item in data["data"]]

    @staticmethod
    def _build_messages(request: TextGenerationRequest) -> list[dict]:
        messages = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.extend(request.messages)
        return messages
