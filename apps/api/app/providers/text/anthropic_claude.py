"""Anthropic Claude text/LLM provider."""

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


class AnthropicProvider(TextProvider):
    provider_id = "anthropic"
    display_name = "Anthropic Claude"
    is_local = False
    capabilities = [
        ModelCapability.TEXT_GENERATION,
        ModelCapability.TEXT_STREAMING,
        ModelCapability.VISION,
        ModelCapability.EMBEDDINGS,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://api.anthropic.com"
        self._default_model: str = "claude-sonnet-4-20250514"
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
                "x-api-key": self._api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            timeout=120.0,
        )

    async def health_check(self) -> bool:
        if not self._api_key:
            return False
        try:
            client = self._get_client()
            resp = await client.post(
                "/v1/messages",
                json={
                    "model": self._default_model,
                    "max_tokens": 1,
                    "messages": [{"role": "user", "content": "hi"}],
                },
            )
            return resp.status_code in (200, 429)  # 429 = rate limited but alive
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {"id": "claude-opus-4-20250514", "name": "Claude Opus 4", "description": "Most capable model"},
            {"id": "claude-sonnet-4-20250514", "name": "Claude Sonnet 4", "description": "Balanced performance"},
            {"id": "claude-haiku-35-20241022", "name": "Claude Haiku 3.5", "description": "Fast and efficient"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(
            base_url=self._base_url,
            headers={
                "x-api-key": self._api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            timeout=120.0,
        )

    async def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        payload: dict = {
            "model": model,
            "max_tokens": request.max_tokens,
            "messages": self._format_messages(request.messages),
        }
        if request.system_prompt:
            payload["system"] = request.system_prompt
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.top_p is not None:
            payload["top_p"] = request.top_p
        if request.stop_sequences:
            payload["stop_sequences"] = request.stop_sequences

        try:
            resp = await client.post("/v1/messages", json=payload)
            resp.raise_for_status()
            data = resp.json()

            text = ""
            for block in data.get("content", []):
                if block["type"] == "text":
                    text += block["text"]

            return TextGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                text=text,
                usage={
                    "input_tokens": data["usage"]["input_tokens"],
                    "output_tokens": data["usage"]["output_tokens"],
                },
                finish_reason=data.get("stop_reason", "end_turn"),
            )
        except Exception as e:
            return TextGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def generate_stream(self, request: TextGenerationRequest) -> AsyncIterator[str]:
        model = request.model or self._default_model
        client = self._get_client()

        payload: dict = {
            "model": model,
            "max_tokens": request.max_tokens,
            "messages": self._format_messages(request.messages),
            "stream": True,
        }
        if request.system_prompt:
            payload["system"] = request.system_prompt
        if request.temperature is not None:
            payload["temperature"] = request.temperature

        async with client.stream("POST", "/v1/messages", json=payload) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    if data["type"] == "content_block_delta":
                        delta = data.get("delta", {})
                        if delta.get("type") == "text_delta":
                            yield delta["text"]

    async def generate_embeddings(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        # Anthropic doesn't have a native embeddings API
        # Use Voyage AI (Anthropic's partner) or return empty
        raise NotImplementedError("Use Voyage AI or another provider for embeddings")

    @staticmethod
    def _format_messages(messages: list[dict]) -> list[dict]:
        formatted = []
        for msg in messages:
            role = msg.get("role", "user")
            if role == "system":
                continue  # handled via system param
            content = msg.get("content", "")
            if isinstance(content, str):
                formatted.append({"role": role, "content": content})
            else:
                formatted.append({"role": role, "content": content})
        return formatted
