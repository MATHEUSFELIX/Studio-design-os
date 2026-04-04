"""Groq text/LLM provider (OpenAI-compatible, ultra-fast inference)."""

from app.providers.text.openai_gpt import OpenAITextProvider


class GroqProvider(OpenAITextProvider):

    def __init__(self):
        super().__init__(
            provider_id="groq",
            display_name="Groq",
            base_url="https://api.groq.com/openai/v1",
            default_model="llama-3.1-70b-versatile",
        )

    async def list_models(self) -> list[dict]:
        return [
            {"id": "llama-3.1-70b-versatile", "name": "Llama 3.1 70B", "description": "Fast Llama inference"},
            {"id": "llama-3.1-8b-instant", "name": "Llama 3.1 8B", "description": "Ultra-fast small model"},
            {"id": "mixtral-8x7b-32768", "name": "Mixtral 8x7B", "description": "Mistral MoE on Groq"},
            {"id": "gemma2-9b-it", "name": "Gemma 2 9B", "description": "Google Gemma on Groq"},
        ]
