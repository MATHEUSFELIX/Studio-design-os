"""DeepSeek text/LLM provider (OpenAI-compatible)."""

from app.providers.text.openai_gpt import OpenAITextProvider


class DeepSeekProvider(OpenAITextProvider):

    def __init__(self):
        super().__init__(
            provider_id="deepseek",
            display_name="DeepSeek",
            base_url="https://api.deepseek.com/v1",
            default_model="deepseek-chat",
        )

    async def list_models(self) -> list[dict]:
        return [
            {"id": "deepseek-chat", "name": "DeepSeek Chat", "description": "General conversation model"},
            {"id": "deepseek-reasoner", "name": "DeepSeek Reasoner", "description": "Chain-of-thought reasoning"},
        ]
