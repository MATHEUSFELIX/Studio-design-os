"""Together AI text/LLM provider (OpenAI-compatible)."""

from app.providers.text.openai_gpt import OpenAITextProvider


class TogetherTextProvider(OpenAITextProvider):

    def __init__(self):
        super().__init__(
            provider_id="together_text",
            display_name="Together AI",
            base_url="https://api.together.xyz/v1",
            default_model="meta-llama/Llama-3.1-70B-Instruct-Turbo",
        )

    async def list_models(self) -> list[dict]:
        return [
            {"id": "meta-llama/Llama-3.1-70B-Instruct-Turbo", "name": "Llama 3.1 70B", "description": "Meta Llama 3.1"},
            {"id": "meta-llama/Llama-3.1-405B-Instruct-Turbo", "name": "Llama 3.1 405B", "description": "Largest Llama"},
            {"id": "meta-llama/Llama-4-Scout-17B-16E-Instruct", "name": "Llama 4 Scout", "description": "Llama 4 MoE"},
            {"id": "Qwen/Qwen2.5-72B-Instruct-Turbo", "name": "Qwen 2.5 72B", "description": "Alibaba Qwen"},
            {"id": "mistralai/Mixtral-8x22B-Instruct-v0.1", "name": "Mixtral 8x22B", "description": "Mistral MoE"},
        ]
