"""Global provider registry — instantiates and registers all providers."""

import logging

from app.providers.base import ProviderConfig, ProviderRegistry

# Image providers
from app.providers.image.openai_dalle import OpenAIDalleProvider
from app.providers.image.stability import StabilityProvider
from app.providers.image.replicate import ReplicateProvider
from app.providers.image.fal_ai import FalAIProvider
from app.providers.image.huggingface import HuggingFaceImageProvider
from app.providers.image.together import TogetherImageProvider
from app.providers.image.google_imagen import GoogleImagenProvider

# Text providers
from app.providers.text.anthropic_claude import AnthropicProvider
from app.providers.text.openai_gpt import OpenAITextProvider
from app.providers.text.google_gemini import GoogleGeminiProvider
from app.providers.text.mistral import MistralProvider
from app.providers.text.deepseek import DeepSeekProvider
from app.providers.text.cohere import CohereProvider
from app.providers.text.xai_grok import XAIGrokProvider
from app.providers.text.together import TogetherTextProvider
from app.providers.text.groq import GroqProvider

# Local providers
from app.providers.local.ollama import OllamaProvider
from app.providers.local.llamacpp import LlamaCppProvider
from app.providers.local.comfyui import ComfyUIProvider
from app.providers.local.automatic1111 import Automatic1111Provider

logger = logging.getLogger(__name__)

# Singleton registry
_registry: ProviderRegistry | None = None


def get_registry() -> ProviderRegistry:
    """Get or create the global provider registry."""
    global _registry
    if _registry is None:
        _registry = _create_registry()
    return _registry


def _create_registry() -> ProviderRegistry:
    """Create and populate the provider registry with all available providers."""
    registry = ProviderRegistry()

    # ── Image Providers ──
    image_providers = [
        OpenAIDalleProvider(),
        StabilityProvider(),
        ReplicateProvider(),
        FalAIProvider(),
        HuggingFaceImageProvider(),
        TogetherImageProvider(),
        GoogleImagenProvider(),
        ComfyUIProvider(),
        Automatic1111Provider(),
    ]
    for p in image_providers:
        registry.register_image_provider(p)
        logger.info("Registered image provider: %s", p.provider_id)

    # ── Text Providers ──
    text_providers = [
        AnthropicProvider(),
        OpenAITextProvider(),
        GoogleGeminiProvider(),
        MistralProvider(),
        DeepSeekProvider(),
        CohereProvider(),
        XAIGrokProvider(),
        TogetherTextProvider(),
        GroqProvider(),
        OllamaProvider(),
        LlamaCppProvider(),
    ]
    for p in text_providers:
        registry.register_text_provider(p)
        logger.info("Registered text provider: %s", p.provider_id)

    return registry


async def auto_configure_from_env(registry: ProviderRegistry | None = None) -> None:
    """Auto-configure providers from environment variables.

    Checks both bare names (OPENAI_API_KEY) and VITE_-prefixed variants
    (VITE_OPENAI_API_KEY) so a single .env works for both frontend and backend.
    """
    import os

    if registry is None:
        registry = get_registry()

    def _getenv(*names: str) -> str:
        """Return the first non-empty value among the given env var names."""
        for name in names:
            val = os.getenv(name, "").strip()
            if val:
                return val
        return ""

    # provider_id ->
    #   (key_vars: list[str], url_vars: list[str], model_vars: list[str])
    # Each list is checked in order; first non-empty value wins.
    env_mappings: dict[str, tuple[list[str], list[str], list[str]]] = {
        "openai_dalle": (
            ["OPENAI_API_KEY", "VITE_OPENAI_API_KEY"],
            ["OPENAI_BASE_URL", "VITE_OPENAI_BASE_URL"],
            ["OPENAI_IMAGE_MODEL", "VITE_OPENAI_IMAGE_MODEL"],
        ),
        "openai_text": (
            ["OPENAI_API_KEY", "VITE_OPENAI_API_KEY"],
            ["OPENAI_BASE_URL", "VITE_OPENAI_BASE_URL"],
            ["OPENAI_MODEL", "VITE_OPENAI_MODEL"],
        ),
        "stability": (
            ["STABILITY_API_KEY", "VITE_STABILITY_API_KEY"],
            [],
            [],
        ),
        "replicate": (
            ["REPLICATE_API_TOKEN", "VITE_REPLICATE_API_TOKEN"],
            [],
            [],
        ),
        "fal_ai": (
            ["FAL_KEY", "VITE_FAL_KEY"],
            [],
            [],
        ),
        "huggingface_image": (
            ["HF_API_TOKEN", "VITE_HF_API_TOKEN"],
            [],
            [],
        ),
        "together_image": (
            ["TOGETHER_API_KEY", "VITE_TOGETHER_API_KEY"],
            [],
            [],
        ),
        "together_text": (
            ["TOGETHER_API_KEY", "VITE_TOGETHER_API_KEY"],
            [],
            [],
        ),
        # Gemini API key works for both google_imagen (generateContent) and google_gemini
        "google_imagen": (
            ["GOOGLE_AI_API_KEY", "VITE_GEMINI_API_KEY", "GEMINI_API_KEY"],
            [],
            ["GEMINI_IMAGE_MODEL", "VITE_GEMINI_IMAGE_MODEL"],
        ),
        "google_gemini": (
            ["GOOGLE_AI_API_KEY", "VITE_GEMINI_API_KEY", "GEMINI_API_KEY"],
            [],
            ["GEMINI_MODEL", "VITE_GEMINI_MODEL"],
        ),
        "anthropic": (
            ["ANTHROPIC_API_KEY", "VITE_ANTHROPIC_API_KEY"],
            [],
            ["ANTHROPIC_MODEL", "VITE_ANTHROPIC_MODEL"],
        ),
        "mistral": (
            ["MISTRAL_API_KEY", "VITE_MISTRAL_API_KEY"],
            [],
            [],
        ),
        "deepseek": (
            ["DEEPSEEK_API_KEY", "VITE_DEEPSEEK_API_KEY"],
            [],
            [],
        ),
        "cohere": (
            ["COHERE_API_KEY", "VITE_COHERE_API_KEY"],
            [],
            [],
        ),
        "xai_grok": (
            ["XAI_API_KEY", "VITE_XAI_API_KEY"],
            [],
            [],
        ),
        "groq": (
            ["GROQ_API_KEY", "VITE_GROQ_API_KEY"],
            [],
            [],
        ),
        # Local / cloud providers — key is optional, URL may be set
        "ollama": (
            ["OLLAMA_API_KEY", "VITE_OLLAMA_API_KEY"],
            ["OLLAMA_BASE_URL", "VITE_OLLAMA_BASE_URL"],
            ["OLLAMA_MODEL", "VITE_OLLAMA_MODEL"],
        ),
        "llamacpp": (
            [],
            ["LLAMACPP_BASE_URL"],
            [],
        ),
        "comfyui": (
            [],
            ["COMFYUI_BASE_URL"],
            [],
        ),
        "automatic1111": (
            [],
            ["A1111_BASE_URL"],
            [],
        ),
    }

    for provider_id, (key_vars, url_vars, model_vars) in env_mappings.items():
        api_key = _getenv(*key_vars) if key_vars else ""
        base_url = _getenv(*url_vars) if url_vars else ""
        default_model = _getenv(*model_vars) if model_vars else ""

        # Cloud providers without any key → skip
        if key_vars and not api_key:
            continue

        provider = registry._image_providers.get(provider_id) or registry._text_providers.get(provider_id)
        if not provider:
            continue

        config = ProviderConfig(
            provider_id=provider_id,
            display_name=provider.display_name,
            api_key=api_key,
            api_base_url=base_url or None,
            default_model=default_model or None,
            is_local=provider.is_local,
            is_enabled=True,
        )

        try:
            await registry.configure_provider(config)
            logger.info("Auto-configured provider: %s (key=%s)", provider_id, "yes" if api_key else "no")
        except Exception as e:
            logger.warning("Failed to configure %s: %s", provider_id, e)
