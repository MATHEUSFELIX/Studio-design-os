"""Base classes for the model provider abstraction layer."""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, AsyncIterator


class ModelCapability(str, Enum):
    TEXT_GENERATION = "text_generation"
    TEXT_CHAT = "text_chat"
    TEXT_STREAMING = "text_streaming"
    IMAGE_GENERATION = "image_generation"
    IMAGE_EDIT = "image_edit"
    IMAGE_VARIATION = "image_variation"
    IMAGE_UPSCALE = "image_upscale"
    IMAGE_TO_IMAGE = "image_to_image"
    VISION = "vision"
    EMBEDDINGS = "embeddings"


@dataclass
class ProviderConfig:
    provider_id: str
    display_name: str
    api_key: str = ""
    api_base_url: str = ""
    is_local: bool = False
    is_enabled: bool = True
    default_model: str = ""
    extra: dict = field(default_factory=dict)


@dataclass
class GenerationRequest:
    prompt: str
    model: str = ""
    extra_params: dict = field(default_factory=dict)


@dataclass
class GenerationResult:
    success: bool
    provider_id: str
    model: str
    data: Any = None
    error: str | None = None
    usage: dict = field(default_factory=dict)
    metadata: dict = field(default_factory=dict)


@dataclass
class ImageGenerationRequest(GenerationRequest):
    negative_prompt: str = ""
    width: int = 512
    height: int = 512
    num_images: int = 1
    guidance_scale: float = 7.5
    num_steps: int = 25
    seed: int | None = None
    style: str | None = None
    input_image_url: str | None = None        # For img2img / variations (URL)
    reference_image_bytes: bytes | None = None # For img2img (raw bytes, preferred over URL)


@dataclass
class ImageGenerationResult(GenerationResult):
    image_urls: list[str] = field(default_factory=list)
    image_data: list[bytes] = field(default_factory=list)  # Raw image bytes


@dataclass
class TextGenerationRequest(GenerationRequest):
    system_prompt: str = ""
    messages: list[dict] = field(default_factory=list)  # [{role, content}]
    max_tokens: int = 4096
    temperature: float = 0.7
    top_p: float = 1.0
    stream: bool = False
    stop_sequences: list[str] = field(default_factory=list)


@dataclass
class TextGenerationResult(GenerationResult):
    text: str = ""
    tokens_used: int = 0
    finish_reason: str = ""


class ModelProvider(ABC):
    """Base class for all model providers."""

    provider_id: str = ""
    display_name: str = ""
    is_local: bool = False
    capabilities: list[ModelCapability] = []

    @abstractmethod
    async def initialize(self, config: ProviderConfig) -> None:
        """Initialize the provider with configuration."""
        pass

    @abstractmethod
    async def health_check(self) -> bool:
        """Check if the provider is available and healthy."""
        pass

    @abstractmethod
    async def list_models(self) -> list[dict]:
        """List available models from this provider."""
        pass

    def supports(self, capability: ModelCapability) -> bool:
        return capability in self.capabilities


class ImageProvider(ModelProvider):
    """Base class for image generation providers."""

    @abstractmethod
    async def generate_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        pass

    async def edit_image(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        raise NotImplementedError(f"{self.provider_id} does not support image editing")

    async def create_variation(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        raise NotImplementedError(f"{self.provider_id} does not support variations")

    async def upscale(self, request: ImageGenerationRequest) -> ImageGenerationResult:
        raise NotImplementedError(f"{self.provider_id} does not support upscaling")


class TextProvider(ModelProvider):
    """Base class for text/LLM providers."""

    @abstractmethod
    async def generate_text(self, request: TextGenerationRequest) -> TextGenerationResult:
        pass

    async def generate_stream(self, request: TextGenerationRequest) -> AsyncIterator[str]:
        raise NotImplementedError(f"{self.provider_id} does not support streaming")
        yield  # Make it an async generator

    async def generate_embeddings(self, texts: list[str], model: str = "") -> list[list[float]]:
        raise NotImplementedError(f"{self.provider_id} does not support embeddings")


class ProviderRegistry:
    """Registry for all available model providers."""

    def __init__(self):
        self._image_providers: dict[str, ImageProvider] = {}
        self._text_providers: dict[str, TextProvider] = {}
        self._configs: dict[str, ProviderConfig] = {}

    def register_image_provider(self, provider: ImageProvider) -> None:
        self._image_providers[provider.provider_id] = provider

    def register_text_provider(self, provider: TextProvider) -> None:
        self._text_providers[provider.provider_id] = provider

    def get_image_provider(self, provider_id: str) -> ImageProvider | None:
        return self._image_providers.get(provider_id)

    def get_text_provider(self, provider_id: str) -> TextProvider | None:
        return self._text_providers.get(provider_id)

    def list_image_providers(self) -> list[dict]:
        return [
            {
                "provider_id": p.provider_id,
                "display_name": p.display_name,
                "is_local": p.is_local,
                "capabilities": [c.value for c in p.capabilities],
                "is_enabled": self._configs.get(p.provider_id, ProviderConfig(p.provider_id, p.display_name)).is_enabled,
            }
            for p in self._image_providers.values()
        ]

    def list_text_providers(self) -> list[dict]:
        return [
            {
                "provider_id": p.provider_id,
                "display_name": p.display_name,
                "is_local": p.is_local,
                "capabilities": [c.value for c in p.capabilities],
                "is_enabled": self._configs.get(p.provider_id, ProviderConfig(p.provider_id, p.display_name)).is_enabled,
            }
            for p in self._text_providers.values()
        ]

    async def configure_provider(self, config: ProviderConfig) -> bool:
        self._configs[config.provider_id] = config
        provider = self._image_providers.get(config.provider_id) or self._text_providers.get(config.provider_id)
        if provider:
            await provider.initialize(config)
            return True
        return False

    def get_config(self, provider_id: str) -> ProviderConfig | None:
        return self._configs.get(provider_id)

    async def get_healthy_image_provider(self, preferred: str | None = None) -> ImageProvider | None:
        """Get a healthy image provider, preferring the specified one."""
        if preferred and preferred in self._image_providers:
            p = self._image_providers[preferred]
            if await p.health_check():
                return p
        for p in self._image_providers.values():
            cfg = self._configs.get(p.provider_id)
            if cfg and not cfg.is_enabled:
                continue
            if await p.health_check():
                return p
        return None

    async def get_healthy_text_provider(self, preferred: str | None = None) -> TextProvider | None:
        if preferred and preferred in self._text_providers:
            p = self._text_providers[preferred]
            if await p.health_check():
                return p
        for p in self._text_providers.values():
            cfg = self._configs.get(p.provider_id)
            if cfg and not cfg.is_enabled:
                continue
            if await p.health_check():
                return p
        return None
