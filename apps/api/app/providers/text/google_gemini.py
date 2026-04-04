"""Google Gemini text/LLM provider."""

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


class GoogleGeminiProvider(TextProvider):
    provider_id = "google_gemini"
    display_name = "Google Gemini"
    is_local = False
    capabilities = [
        ModelCapability.TEXT_GENERATION,
        ModelCapability.TEXT_STREAMING,
        ModelCapability.VISION,
        ModelCapability.EMBEDDINGS,
    ]

    def __init__(self):
        self._api_key: str = ""
        self._base_url: str = "https://generativelanguage.googleapis.com/v1beta"
        self._default_model: str = "gemini-2.5-pro"
        self._client: httpx.AsyncClient | None = None

    async def initialize(self, config: ProviderConfig) -> None:
        self._api_key = config.api_key
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            timeout=120.0,
        )

    async def health_check(self) -> bool:
        if not self._api_key:
            return False
        try:
            client = self._get_client()
            resp = await client.get(f"/models?key={self._api_key}")
            return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> list[dict]:
        return [
            {"id": "gemini-2.5-pro", "name": "Gemini 2.5 Pro", "description": "Most capable Gemini"},
            {"id": "gemini-2.5-flash", "name": "Gemini 2.5 Flash", "description": "Fast and efficient"},
            {"id": "gemini-2.0-flash", "name": "Gemini 2.0 Flash", "description": "Previous gen flash"},
        ]

    def _get_client(self) -> httpx.AsyncClient:
        if self._client:
            return self._client
        return httpx.AsyncClient(base_url=self._base_url, timeout=120.0)

    async def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        model = request.model or self._default_model
        client = self._get_client()

        contents = self._format_contents(request)
        payload: dict = {"contents": contents}

        generation_config: dict = {}
        if request.max_tokens:
            generation_config["maxOutputTokens"] = request.max_tokens
        if request.temperature is not None:
            generation_config["temperature"] = request.temperature
        if request.top_p is not None:
            generation_config["topP"] = request.top_p
        if request.stop_sequences:
            generation_config["stopSequences"] = request.stop_sequences
        if generation_config:
            payload["generationConfig"] = generation_config

        if request.system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": request.system_prompt}]}

        try:
            resp = await client.post(
                f"/models/{model}:generateContent?key={self._api_key}",
                json=payload,
            )
            resp.raise_for_status()
            data = resp.json()

            candidates = data.get("candidates", [])
            if not candidates:
                return TextGenerationResult(
                    success=False, provider_id=self.provider_id, model=model,
                    error="No candidates returned",
                )

            text = ""
            for part in candidates[0].get("content", {}).get("parts", []):
                if "text" in part:
                    text += part["text"]

            usage_meta = data.get("usageMetadata", {})
            return TextGenerationResult(
                success=True,
                provider_id=self.provider_id,
                model=model,
                text=text,
                usage={
                    "input_tokens": usage_meta.get("promptTokenCount", 0),
                    "output_tokens": usage_meta.get("candidatesTokenCount", 0),
                },
                finish_reason=candidates[0].get("finishReason", "STOP"),
            )
        except Exception as e:
            return TextGenerationResult(
                success=False, provider_id=self.provider_id, model=model, error=str(e),
            )

    async def generate_stream(self, request: TextGenerationRequest) -> AsyncIterator[str]:
        model = request.model or self._default_model
        client = self._get_client()

        contents = self._format_contents(request)
        payload: dict = {"contents": contents}
        if request.system_prompt:
            payload["systemInstruction"] = {"parts": [{"text": request.system_prompt}]}
        if request.max_tokens:
            payload["generationConfig"] = {"maxOutputTokens": request.max_tokens}

        async with client.stream(
            "POST",
            f"/models/{model}:streamGenerateContent?alt=sse&key={self._api_key}",
            json=payload,
        ) as resp:
            async for line in resp.aiter_lines():
                if line.startswith("data: "):
                    data = json.loads(line[6:])
                    for candidate in data.get("candidates", []):
                        for part in candidate.get("content", {}).get("parts", []):
                            if "text" in part:
                                yield part["text"]

    async def generate_embeddings(self, texts: list[str], model: str | None = None) -> list[list[float]]:
        embed_model = model or "text-embedding-004"
        client = self._get_client()

        results = []
        for text in texts:
            resp = await client.post(
                f"/models/{embed_model}:embedContent?key={self._api_key}",
                json={"model": f"models/{embed_model}", "content": {"parts": [{"text": text}]}},
            )
            resp.raise_for_status()
            data = resp.json()
            results.append(data["embedding"]["values"])
        return results

    @staticmethod
    def _format_contents(request: TextGenerationRequest) -> list[dict]:
        contents = []
        for msg in request.messages:
            role = "user" if msg.get("role") in ("user", "system") else "model"
            contents.append({"role": role, "parts": [{"text": msg["content"]}]})
        return contents
