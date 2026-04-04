"""llama.cpp server text/LLM provider (OpenAI-compatible endpoint)."""

from app.providers.text.openai_gpt import OpenAITextProvider
from app.providers.base import ProviderConfig


class LlamaCppProvider(OpenAITextProvider):
    """llama.cpp server exposes an OpenAI-compatible API."""

    is_local = True

    def __init__(self):
        super().__init__(
            provider_id="llamacpp",
            display_name="llama.cpp (Local)",
            base_url="http://localhost:8080/v1",
            default_model="local-model",
        )

    async def initialize(self, config: ProviderConfig) -> None:
        if config.api_base_url:
            self._base_url = config.api_base_url
        if config.default_model:
            self._default_model = config.default_model
        # llama.cpp doesn't need an API key
        self._api_key = config.api_key or "no-key"
        import httpx
        self._client = httpx.AsyncClient(
            base_url=self._base_url,
            headers={"Authorization": f"Bearer {self._api_key}"},
            timeout=300.0,
        )

    async def health_check(self) -> bool:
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
                return [{"id": m["id"], "name": m["id"], "description": "Local model"} for m in data.get("data", [])]
        except Exception:
            pass
        return [{"id": "local-model", "name": "Local Model", "description": "llama.cpp loaded model"}]
