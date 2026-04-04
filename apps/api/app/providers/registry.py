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

    Looks for env vars like:
      OPENAI_API_KEY, ANTHROPIC_API_KEY, STABILITY_API_KEY, etc.
    """
    import os

    if registry is None:
        registry = get_registry()

    env_mappings = {
        # provider_id -> (env_var_for_key, optional_env_var_for_base_url)
        "openai_dalle": ("OPENAI_API_KEY", None),
        "openai_text": ("OPENAI_API_KEY", None),
        "stability": ("STABILITY_API_KEY", None),
        "replicate": ("REPLICATE_API_TOKEN", None),
        "fal_ai": ("FAL_KEY", None),
        "huggingface_image": ("HF_API_TOKEN", None),
        "together_image": ("TOGETHER_API_KEY", None),
        "together_text": ("TOGETHER_API_KEY", None),
        "google_imagen": ("GOOGLE_AI_API_KEY", None),
        "google_gemini": ("GOOGLE_AI_API_KEY", None),
        "anthropic": ("ANTHROPIC_API_KEY", None),
        "mistral": ("MISTRAL_API_KEY", None),
        "deepseek": ("DEEPSEEK_API_KEY", None),
        "cohere": ("COHERE_API_KEY", None),
        "xai_grok": ("XAI_API_KEY", None),
        "groq": ("GROQ_API_KEY", None),
        # Local providers (no key needed)
        "ollama": (None, "OLLAMA_BASE_URL"),
        "llamacpp": (None, "LLAMACPP_BASE_URL"),
        "comfyui": (None, "COMFYUI_BASE_URL"),
        "automatic1111": (None, "A1111_BASE_URL"),
    }

    for provider_id, (key_env, url_env) in env_mappings.items():
        api_key = os.getenv(key_env, "") if key_env else ""
        base_url = os.getenv(url_env, "") if url_env else ""

        # Skip cloud providers without keys
        if key_env and not api_key:
            continue

        # For local providers, only configure if they have a custom URL or we try the default
        provider = registry._image_providers.get(provider_id) or registry._text_providers.get(provider_id)
        if not provider:
            continue

        config = ProviderConfig(
            provider_id=provider_id,
            display_name=provider.display_name,
            api_key=api_key,
            api_base_url=base_url,
            is_local=provider.is_local,
            is_enabled=True,
        )

        try:
            await registry.configure_provider(config)
            logger.info("Auto-configured provider: %s", provider_id)
        except Exception as e:
            logger.warning("Failed to configure %s: %s", provider_id, e)
