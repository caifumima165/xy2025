"""Utility functions."""

from typing import Dict, Any
from .providers.base import BaseLLMProvider
from .providers.openai_provider import OpenAIProvider
from .providers.anthropic_provider import AnthropicProvider
from .providers.ollama_provider import OllamaProvider


def create_provider(provider_type: str, config: Dict[str, Any]) -> BaseLLMProvider:
    """Factory function to create LLM provider instances.

    Args:
        provider_type: Type of provider ("openai", "anthropic", "ollama")
        config: Provider configuration

    Returns:
        Provider instance

    Raises:
        ValueError: If provider type is not supported
    """
    providers = {
        "openai": OpenAIProvider,
        "anthropic": AnthropicProvider,
        "ollama": OllamaProvider,
    }

    provider_class = providers.get(provider_type.lower())
    if not provider_class:
        raise ValueError(
            f"Unsupported provider type: {provider_type}. "
            f"Supported types: {', '.join(providers.keys())}"
        )

    return provider_class(config)
