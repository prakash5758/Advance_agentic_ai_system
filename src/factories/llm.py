"""
LLM Client Factory.

Provides a simple function-based interface to create and get LLM clients.
Designed for easy use in chains, agents, and other agentic workflows.
"""

from enum import Enum
from typing import Optional, Union

from src.adapters.llm import GroqLLMAdapter, OllamaLLMAdapter
from src.core import settings
from src.core.logging_config import get_logger

logger = get_logger(__name__)


class LLMProvider(str, Enum):
    """Available LLM providers."""

    GROQ = "groq"
    OLLAMA = "ollama"


# Cache for client instances
_client_cache: dict = {}


def get_llm_client(
    provider: Union[str, LLMProvider] = LLMProvider.GROQ, use_cache: bool = True, **config_kwargs
) -> Union[GroqLLMAdapter, OllamaLLMAdapter]:
    """
    Get an LLM client for invoking models and building chains.

    This is the primary function for getting configured LLM clients throughout the project.

    Args:
        provider: LLM provider name ('groq' or 'ollama')
        use_cache: Whether to cache and reuse client instances (default: True)
        **config_kwargs: Additional configuration for the LLM client

    Returns:
        Configured LLM client ready for generating text, streaming, or chain building

    Examples:
        # Get default Groq client
        client = get_llm_client()
        response = client.generate("What is AI?")

        # Get Ollama client
        client = get_llm_client("ollama")
        response = client.generate("Explain machine learning")

        # Get client without caching
        client = get_llm_client("groq", use_cache=False)

        # Get client with custom configuration
        client = get_llm_client("groq", temperature=0.5, max_tokens=1000)

        # Use in chains (with LangChain, etc.)
        from src.factories.llm import get_llm_client
        llm = get_llm_client()
        # chain = some_chain | llm | output_parser
    """
    # Convert to enum if it's a string, otherwise use as is
    if isinstance(provider, str):
        provider = LLMProvider(provider.lower())
    else:
        provider = LLMProvider(provider.value)

    cache_key = f"{provider.value}_{str(sorted(config_kwargs.items()))}"

    # Return cached client if available
    if use_cache and cache_key in _client_cache:
        logger.debug(f"Using cached {provider.value} client")
        return _client_cache[cache_key]

    # Create new client
    try:
        logger.info(f"Creating {provider.value} LLM client")

        if provider == LLMProvider.GROQ:
            client = GroqLLMAdapter(**config_kwargs)

        elif provider == LLMProvider.OLLAMA:
            client = OllamaLLMAdapter(**config_kwargs)

        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")

        # Cache the client
        if use_cache:
            _client_cache[cache_key] = client
            logger.debug(f"Cached {provider.value} client")

        return client

    except Exception as e:
        logger.error(f"Failed to create {provider.value} LLM client: {str(e)}")
        raise


def get_default_client() -> Union[GroqLLMAdapter, OllamaLLMAdapter]:
    """
    Get the default LLM client based on configuration.

    Prefers Groq if API key is configured, otherwise falls back to Ollama.

    Returns:
        Default configured LLM client

    Example:
        client = get_default_client()
        response = client.generate("Hello!")
    """
    if settings.GROQ_API_KEY:
        return get_llm_client(LLMProvider.GROQ)
    else:
        logger.info("Groq API key not configured, using Ollama as default")
        return get_llm_client(LLMProvider.OLLAMA)


def clear_client_cache() -> None:
    """
    Clear all cached client instances.

    Useful for testing or when you need to reset client configurations.
    """
    _client_cache.clear()
    logger.info("LLM client cache cleared")


def list_available_providers() -> list[str]:
    """
    List all available LLM providers.

    Returns:
        List of provider names
    """
    return [p.value for p in LLMProvider]


def get_provider_info(provider: Union[str, LLMProvider]) -> dict:
    """
    Get information about an LLM provider.

    Args:
        provider: Provider name

    Returns:
        Dictionary with provider details
    """
    client = get_llm_client(provider, use_cache=False)
    return client.get_info()
