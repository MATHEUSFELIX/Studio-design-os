"""xAI Grok text/LLM provider (OpenAI-compatible)."""

from app.providers.text.openai_gpt import OpenAITextProvider


class XAIGrokProvider(OpenAITextProvider):

    def __init__(self):
        super().__init__(
            provider_id="xai_grok",
            display_name="xAI Grok",
            base_url="https://api.x.ai/v1",
            default_model="grok-3",
        )

    async def list_models(self) -> list[dict]:
        return [
            {"id": "grok-3", "name": "Grok 3", "description": "Most capable Grok model"},
            {"id": "grok-3-mini", "name": "Grok 3 Mini", "description": "Fast reasoning model"},
        ]
