"""
Model Provider Abstraction Layer
=================================
Unified interface for all AI model providers (image + text).
Supports online APIs (OpenAI, Anthropic, Stability, etc.) and
offline/local models (Ollama, ComfyUI, AUTOMATIC1111, etc.).
"""

from app.providers.base import (
    ModelProvider,
    ImageProvider,
    TextProvider,
    ProviderRegistry,
    ModelCapability,
    ProviderConfig,
    GenerationRequest,
    GenerationResult,
    ImageGenerationRequest,
    ImageGenerationResult,
    TextGenerationRequest,
    TextGenerationResult,
)
from app.providers.registry import get_registry

__all__ = [
    "ModelProvider", "ImageProvider", "TextProvider",
    "ProviderRegistry", "ModelCapability", "ProviderConfig",
    "GenerationRequest", "GenerationResult",
    "ImageGenerationRequest", "ImageGenerationResult",
    "TextGenerationRequest", "TextGenerationResult",
    "get_registry",
]
