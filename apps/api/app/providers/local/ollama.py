"""Ollama provider — local daemon or Ollama Cloud.

Modes
-----
Local  (no API key)
    Talks to a running ``ollama serve`` daemon at OLLAMA_BASE_URL
    (default http://localhost:11434).  Uses OpenAI-compatible endpoints
    which Ollama has supported since v0.1.15.

Cloud  (OLLAMA_API_KEY present)
    Talks to https://api.ollama.com using the same OpenAI-compatible
    endpoint format with ``Authorization: Bearer <key>``.
    ``is_local`` is set to ``False`` so the UI shows it as an online model.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

import httpx

from app.providers.base import (
    ModelCapability,
    ProviderConfig,
    TextGenerationRequest,
    TextGenerationResult,
    TextProvider,
)

_LOCAL_DEFAULT_URL  = "http://localhost:11434"
_CLOUD_DEFAULT_URL  = "https://api.ollama.com"
_DEFAULT_MODEL      = "llama3.1"


class OllamaProvider(TextProvider):
    provider_id  = "ollama"
    display_name = "Ollama"
    capabilities = [
        ModelCapability.TEXT_GENERATION,
        ModelCapability.TEXT_STREAMING,
        ModelCapability.VISION,
        ModelCapability.EMBEDDINGS,
    ]

    def __init__(self) -> None:
        # Instance-level is_local (overrides class attribute) — updated in initialize()
        self.is_local: bool        = True
        self._api_key: str         = ""
        self._base_url: str        = _LOCAL_DEFAULT_URL
        self._default_model: str   = _DEFAULT_MODEL
        self._client: httpx.AsyncClient | None = None

    # ── Lifecycle ────────────────────────────────────────────────────────────

    async def initialize(self, config: ProviderConfig) -> None:
        self._api_key = config.api_key or ""

        # Determine base URL
        if config.api_base_url:
            self._base_url = config.api_base_url
        elif self._api_key:
            self._base_url = _CLOUD_DEFAULT_URL  # default to cloud endpoint

        if config.default_model:
            self._default_model = config.default_model

        # Switch display name and locality flag based on whether we have a key
        if self._api_key:
            self.is_local    = False
            self.display_name = "Ollama Cloud"
        else:
            self.is_local    = True
            self.display_name = "Ollama (Local)"

        headers: dict[str, str] = {}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"

        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers=headers,
            timeout=300.0,
        )

    # ── Health check ─────────────────────────────────────────────────────────

    async def health_check(self) -> bool:
        try:
            resp = await self._get_client().get("/v1/models")
            return resp.status_code == 200
        except Exception:
            return False

    # ── Model list ───────────────────────────────────────────────────────────

    async def list_models(self) -> list[dict]:
        try:
            resp = await self._get_client().get("/v1/models")
            if resp.status_code == 200:
                data = resp.json()
                return [
                    {
                        "id":          m["id"],
                        "name":        m.get("name", m["id"]),
                        "description": m.get("description", ""),
                    }
                    for m in data.get("data", [])
                ]
        except Exception:
            pass
        return [{"id": self._default_model, "name": self._default_model, "description": "Default model"}]

    # ── Text generation ───────────────────────────────────────────────────────

    async def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        model  = request.model or self._default_model
        client = self._get_client()

        messages = self._build_messages(request)
        payload: dict = {
            "model":    model,
            "messages": messages,
            "stream":   False,
        }
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.max_tokens:
            payload["max_tokens"] = request.max_tokens
        if request.top_p is not None:
            payload["top_p"] = request.top_p
        if request.stop_sequences:
            payload["stop"] = request.stop_sequences

        try:
            resp = await client.post("/v1/chat/completions", json=payload)
            resp.raise_for_status()
            data   = resp.json()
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

    # ── Streaming ─────────────────────────────────────────────────────────────

    async def generate_stream(self, request: TextGenerationRequest) -> AsyncIterator[str]:
        model  = request.model or self._default_model
        client = self._get_client()

        messages = self._build_messages(request)
        payload: dict = {
            "model":    model,
            "messages": messages,
            "stream":   True,
        }
        if request.temperature is not None:
            payload["temperature"] = request.temperature
        if request.max_tokens:
            payload["max_tokens"] = request.max_tokens
        if request.top_p is not None:
            payload["top_p"] = request.top_p
        if request.stop_sequences:
            payload["stop"] = request.stop_sequences

        async with client.stream("POST", "/v1/chat/completions", json=payload) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: ") and line.strip() != "data: [DONE]":
                    try:
                        data    = json.loads(line[6:])
                        delta   = data["choices"][0].get("delta", {})
                        content = delta.get("content")
                        if content:
                            yield content
                    except (json.JSONDecodeError, KeyError, IndexError):
                        continue

    # ── Embeddings ────────────────────────────────────────────────────────────

    async def generate_embeddings(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        embed_model = model or "nomic-embed-text"
        client      = self._get_client()
        results: list[list[float]] = []

        for text in texts:
            resp = await client.post(
                "/v1/embeddings",
                json={"model": embed_model, "input": text},
            )
            resp.raise_for_status()
            data = resp.json()
            results.append(data["data"][0]["embedding"])

        return results

    # ── Internal helpers ──────────────────────────────────────────────────────

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        headers: dict[str, str] = {}
        if self._api_key:
            headers["Authorization"] = f"Bearer {self._api_key}"
        return httpx.AsyncClient(base_url=self._base_url, headers=headers, timeout=300.0)

    @staticmethod
    def _build_messages(request: TextGenerationRequest) -> list[dict]:
        messages: list[dict] = []
        if request.system_prompt:
            messages.append({"role": "system", "content": request.system_prompt})
        messages.extend(request.messages)
        return messages
