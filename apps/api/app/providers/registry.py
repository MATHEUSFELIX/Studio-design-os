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

    Checks both bare names (OPENAI_API_KEY) **and** VITE_-prefixed fallbacks
    (VITE_OPENAI_API_KEY) so a single .env file works for both the frontend
    and the FastAPI backend.  Also picks up per-provider default model and
    custom base-URL overrides from environment variables.

    Priority order for each slot: bare name → VITE_ name (first non-empty wins).
    """
    import os

    if registry is None:
        registry = get_registry()

    def _getenv(*names: str) -> str:
        """Return the first non-empty value from the given env-var names."""
        for name in names:
            if name and (v := os.getenv(name, "").strip()):
                return v
        return ""

    # Each entry: (provider_id, required_key_vars, optional_key_vars, url_vars, model_vars)
    #
    # required_key_vars  – if non-empty AND all resolve to "" → provider is skipped
    # optional_key_vars  – checked for api_key even when the provider is not key-gated
    #                      (e.g. Ollama works without a key locally but accepts one for cloud)
    # url_vars           – checked in order; first non-empty wins for api_base_url
    # model_vars         – checked in order; first non-empty wins for default_model
    mappings: list[tuple[str, list[str], list[str], list[str], list[str]]] = [
        # ── Image providers ──────────────────────────────────────────────────
        ("openai_dalle",
         ["OPENAI_API_KEY", "VITE_OPENAI_API_KEY"], [],
         ["VITE_OPENAI_BASE_URL"],
         ["VITE_OPENAI_MODEL"]),
        ("stability",
         ["STABILITY_API_KEY"], [], [], []),
        ("replicate",
         ["REPLICATE_API_TOKEN"], [], [], []),
        ("fal_ai",
         ["FAL_KEY"], [], [], []),
        ("huggingface_image",
         ["HF_API_TOKEN"], [], [], []),
        ("together_image",
         ["TOGETHER_API_KEY"], [], [], []),
        ("google_imagen",
         ["GOOGLE_AI_API_KEY", "VITE_GEMINI_API_KEY"], [], [], []),
        ("comfyui",
         [], [], ["COMFYUI_BASE_URL"], []),
        ("automatic1111",
         [], [], ["A1111_BASE_URL"], []),
        # ── Text providers ───────────────────────────────────────────────────
        ("openai_text",
         ["OPENAI_API_KEY", "VITE_OPENAI_API_KEY"], [],
         ["VITE_OPENAI_BASE_URL"],
         ["VITE_OPENAI_MODEL"]),
        ("anthropic",
         ["ANTHROPIC_API_KEY", "VITE_ANTHROPIC_API_KEY"], [],
         [],
         ["VITE_ANTHROPIC_MODEL"]),
        ("google_gemini",
         ["GOOGLE_AI_API_KEY", "VITE_GEMINI_API_KEY"], [],
         [],
         ["VITE_GEMINI_MODEL"]),
        ("mistral",
         ["MISTRAL_API_KEY"], [], [], []),
        ("deepseek",
         ["DEEPSEEK_API_KEY"], [], [], []),
        ("cohere",
         ["COHERE_API_KEY"], [], [], []),
        ("xai_grok",
         ["XAI_API_KEY"], [], [], []),
        ("groq",
         ["GROQ_API_KEY"], [], [], []),
        ("together_text",
         ["TOGETHER_API_KEY"], [], [], []),
        # ── Local / Cloud hybrid providers ────────────────────────────────────
        # Ollama: no required key (works locally), optional key for cloud mode.
        # When the key is present, OllamaProvider.initialize() switches to cloud
        # mode (is_local=False, OpenAI-compat endpoint, Bearer auth).
        ("ollama",
         [], ["OLLAMA_API_KEY", "VITE_OLLAMA_API_KEY"],
         ["OLLAMA_BASE_URL", "VITE_OLLAMA_BASE_URL"],
         ["OLLAMA_MODEL", "VITE_OLLAMA_MODEL"]),
        ("llamacpp",
         [], [], ["LLAMACPP_BASE_URL"], []),
    ]

    for provider_id, req_key_vars, opt_key_vars, url_vars, model_vars in mappings:
        # Resolve API key: required slot first, then optional slot
        api_key       = _getenv(*req_key_vars) if req_key_vars else ""
        if not api_key and opt_key_vars:
            api_key   = _getenv(*opt_key_vars)
        base_url      = _getenv(*url_vars)   if url_vars   else ""
        default_model = _getenv(*model_vars) if model_vars else ""

        # Skip providers that need a key but don't have one
        if req_key_vars and not api_key:
            continue

        provider = (
            registry._image_providers.get(provider_id)
            or registry._text_providers.get(provider_id)
        )
        if not provider:
            continue

        config = ProviderConfig(
            provider_id=provider_id,
            display_name=provider.display_name,
            api_key=api_key,
            api_base_url=base_url,
            is_local=provider.is_local,
            is_enabled=True,
            default_model=default_model,
        )

        try:
            await registry.configure_provider(config)
            logger.info(
                "Auto-configured provider: %s  model=%s  local=%s",
                provider_id, default_model or "(default)", provider.is_local,
            )
        except Exception as e:
            logger.warning("Failed to configure %s: %s", provider_id, e)
