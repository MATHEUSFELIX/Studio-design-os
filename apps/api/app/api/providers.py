"""API endpoints for model provider management."""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel

from app.middleware.auth import get_current_user, require_role, CurrentUser
from app.providers.base import ProviderConfig
from app.providers.registry import get_registry

router = APIRouter(prefix="/api/providers", tags=["providers"])


# ── Schemas ──

class ProviderConfigRequest(BaseModel):
    provider_id: str
    api_key: str = ""
    api_base_url: str = ""
    default_model: str = ""
    is_enabled: bool = True


class ProviderStatusResponse(BaseModel):
    provider_id: str
    display_name: str
    is_local: bool
    capabilities: list[str]
    is_enabled: bool
    is_healthy: bool = False


class ProviderModelsResponse(BaseModel):
    provider_id: str
    models: list[dict]


# ── Endpoints ──

@router.get("/image", response_model=list[ProviderStatusResponse])
async def list_image_providers(user: CurrentUser = Depends(get_current_user)):
    """List all registered image generation providers with status."""
    registry = get_registry()
    providers = registry.list_image_providers()
    results = []
    for p in providers:
        provider = registry.get_image_provider(p["provider_id"])
        is_healthy = False
        if provider:
            try:
                is_healthy = await provider.health_check()
            except Exception:
                pass
        results.append(ProviderStatusResponse(
            **p,
            is_healthy=is_healthy,
        ))
    return results


@router.get("/text", response_model=list[ProviderStatusResponse])
async def list_text_providers(user: CurrentUser = Depends(get_current_user)):
    """List all registered text/LLM providers with status."""
    registry = get_registry()
    providers = registry.list_text_providers()
    results = []
    for p in providers:
        provider = registry.get_text_provider(p["provider_id"])
        is_healthy = False
        if provider:
            try:
                is_healthy = await provider.health_check()
            except Exception:
                pass
        results.append(ProviderStatusResponse(
            **p,
            is_healthy=is_healthy,
        ))
    return results


@router.get("/{provider_id}/models", response_model=ProviderModelsResponse)
async def get_provider_models(
    provider_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    """List available models for a specific provider."""
    registry = get_registry()
    provider = registry.get_image_provider(provider_id) or registry.get_text_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_id}' not found")

    models = await provider.list_models()
    return ProviderModelsResponse(provider_id=provider_id, models=models)


@router.post("/configure")
async def configure_provider(
    request: ProviderConfigRequest,
    user: CurrentUser = Depends(require_role("admin")),
):
    """Configure a provider (admin only). Sets API key, base URL, etc."""
    registry = get_registry()
    provider = registry.get_image_provider(request.provider_id) or registry.get_text_provider(request.provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail=f"Provider '{request.provider_id}' not found")

    config = ProviderConfig(
        provider_id=request.provider_id,
        display_name=provider.display_name,
        api_key=request.api_key,
        api_base_url=request.api_base_url,
        is_local=provider.is_local,
        is_enabled=request.is_enabled,
        default_model=request.default_model,
    )

    success = await registry.configure_provider(config)
    if not success:
        raise HTTPException(status_code=500, detail="Failed to configure provider")

    # Health check after configuration
    is_healthy = False
    try:
        is_healthy = await provider.health_check()
    except Exception:
        pass

    return {
        "status": "configured",
        "provider_id": request.provider_id,
        "is_healthy": is_healthy,
    }


@router.post("/{provider_id}/health")
async def check_provider_health(
    provider_id: str,
    user: CurrentUser = Depends(get_current_user),
):
    """Check if a specific provider is healthy/accessible."""
    registry = get_registry()
    provider = registry.get_image_provider(provider_id) or registry.get_text_provider(provider_id)
    if not provider:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_id}' not found")

    try:
        is_healthy = await provider.health_check()
    except Exception as e:
        return {"provider_id": provider_id, "is_healthy": False, "error": str(e)}

    return {"provider_id": provider_id, "is_healthy": is_healthy}


class TestRequest(BaseModel):
    prompt: str = "A vibrant red dress on a fashion model, studio lighting, high quality photograph"


@router.post("/{provider_id}/test")
async def test_provider_generation(
    provider_id: str,
    body: TestRequest,
    user: CurrentUser = Depends(get_current_user),
):
    """
    Run a real live generation test against a provider.
    - Image providers: calls generate_image() with a simple fashion prompt.
    - Text providers: calls generate_text() asking for a confirmation message.
    Returns the actual output so the UI can display it as proof of connectivity.
    """
    from app.providers.base import ImageGenerationRequest, TextGenerationRequest

    registry = get_registry()
    image_provider = registry.get_image_provider(provider_id)
    text_provider = registry.get_text_provider(provider_id)

    if not image_provider and not text_provider:
        raise HTTPException(status_code=404, detail=f"Provider '{provider_id}' not found")

    if image_provider:
        try:
            result = await image_provider.generate_image(
                ImageGenerationRequest(
                    prompt=body.prompt,
                    width=512,
                    height=512,
                    num_images=1,
                    num_steps=10,
                )
            )
            if result.success and result.image_urls:
                return {
                    "provider_id": provider_id,
                    "type": "image",
                    "success": True,
                    "output_url": result.image_urls[0],
                    "model": result.model,
                }
            elif result.success and result.image_data:
                import base64
                b64 = base64.b64encode(result.image_data[0]).decode()
                return {
                    "provider_id": provider_id,
                    "type": "image",
                    "success": True,
                    "output_b64": f"data:image/png;base64,{b64}",
                    "model": result.model,
                }
            else:
                return {"provider_id": provider_id, "type": "image", "success": False, "error": result.error}
        except Exception as e:
            return {"provider_id": provider_id, "type": "image", "success": False, "error": str(e)}

    if text_provider:
        try:
            result = await text_provider.generate_text(
                TextGenerationRequest(
                    prompt="",
                    messages=[{"role": "user", "content": "Reply with exactly: 'Connection successful! I am [your model name].'"}],
                    max_tokens=60,
                    temperature=0.0,
                )
            )
            if result.success:
                return {
                    "provider_id": provider_id,
                    "type": "text",
                    "success": True,
                    "output_text": result.text,
                    "model": result.model,
                }
            else:
                return {"provider_id": provider_id, "type": "text", "success": False, "error": result.error}
        except Exception as e:
            return {"provider_id": provider_id, "type": "text", "success": False, "error": str(e)}
