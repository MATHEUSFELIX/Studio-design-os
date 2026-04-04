"""Mistral AI text/LLM provider."""

from app.providers.text.openai_gpt import OpenAITextProvider


class MistralProvider(OpenAITextProvider):
    """Mistral uses an OpenAI-compatible API."""

    def __init__(self):
        super().__init__(
            provider_id="mistral",
            display_name="Mistral AI",
            base_url="https://api.mistral.ai/v1",
            default_model="mistral-large-latest",
        )

    async def list_models(self) -> list[dict]:
        return [
            {"id": "mistral-large-latest", "name": "Mistral Large", "description": "Most capable Mistral model"},
            {"id": "mistral-medium-latest", "name": "Mistral Medium", "description": "Balanced performance"},
            {"id": "mistral-small-latest", "name": "Mistral Small", "description": "Fast and efficient"},
            {"id": "codestral-latest", "name": "Codestral", "description": "Code-specialized model"},
            {"id": "pixtral-large-latest", "name": "Pixtral Large", "description": "Vision model"},
        ]
