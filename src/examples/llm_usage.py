"""
Example usage of LLM clients for invoking models and building chains.

Demonstrates how to use the get_llm_client function for various LLM operations.
"""

from src.core.logging_config import get_logger
from src.factories import (
    LLMProvider,
    get_default_client,
    get_llm_client,
    get_provider_info,
    list_available_providers,
)

logger = get_logger(__name__)


def example_basic_groq():
    """Example: Basic Groq client usage."""
    print("\n" + "=" * 70)
    print("Example 1: Basic Groq Client")
    print("=" * 70)

    try:
        # Get Groq client
        client = get_llm_client(LLMProvider.GROQ)
        print("✓ Groq client created")
        print(f"  Info: {client.get_info()}")

        # Generate response
        prompt = "What is Python? (answer in one sentence)"
        print(f"\nPrompt: {prompt}")
        response = client.generate(prompt)
        print(f"Response: {response}")

    except Exception as e:
        logger.error(f"Groq example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


def example_basic_ollama():
    """Example: Basic Ollama client usage (local)."""
    print("\n" + "=" * 70)
    print("Example 2: Basic Ollama Client (Local)")
    print("=" * 70)

    try:
        # Get Ollama client
        client = get_llm_client(LLMProvider.OLLAMA, model="llama2")
        print("✓ Ollama client created")
        print(f"  Info: {client.get_info()}")

        # List available models
        models = client.list_models()
        print(f"  Available models: {models}")

        # Generate response
        prompt = "What is Python? (answer in one sentence)"
        print(f"\nPrompt: {prompt}")
        response = client.generate(prompt)
        print(f"Response: {response}")

    except ConnectionError as e:
        logger.warning(f"Ollama server not running: {str(e)}")
        print(f"⚠ Warning: {str(e)}")
        print(f"  To use Ollama, run: ollama serve")
    except Exception as e:
        logger.error(f"Ollama example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


def example_default_client():
    """Example: Using default client based on configuration."""
    print("\n" + "=" * 70)
    print("Example 3: Default LLM Client")
    print("=" * 70)

    try:
        # Get default client (Groq if key configured, else Ollama)
        client = get_default_client()
        print("✓ Default client created")
        print(f"  Info: {client.get_info()}")

        prompt = "Tell me about AI in 2 sentences"
        print(f"\nPrompt: {prompt}")
        response = client.generate(prompt)
        print(f"Response: {response}")

    except Exception as e:
        logger.error(f"Default client example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


def example_custom_config():
    """Example: Creating client with custom configuration."""
    print("\n" + "=" * 70)
    print("Example 4: Custom Configured Client")
    print("=" * 70)

    try:
        # Get client with custom configuration
        client = get_llm_client(
            LLMProvider.GROQ,
            temperature=0.3,  # Lower temperature for more deterministic responses
            max_tokens=500,
        )
        print("✓ Custom configured Groq client created")
        print(f"  Temperature: 0.3")
        print(f"  Max tokens: 500")

        prompt = "Explain quantum computing in simple terms"
        print(f"\nPrompt: {prompt}")
        response = client.generate(prompt)
        print(f"Response: {response}")

    except Exception as e:
        logger.error(f"Custom config example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


def example_streaming():
    """Example: Streaming responses from LLM."""
    print("\n" + "=" * 70)
    print("Example 5: Streaming LLM Responses")
    print("=" * 70)

    try:
        client = get_llm_client(LLMProvider.GROQ)
        print("✓ Groq client created for streaming")

        prompt = "Explain machine learning"
        print(f"\nPrompt: {prompt}")
        print("\nStreaming response:")
        print("-" * 50)

        for chunk in client.stream(prompt):
            print(chunk, end="", flush=True)

        print("\n" + "-" * 50)

    except Exception as e:
        logger.error(f"Streaming example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


def example_with_system_prompt():
    """Example: Using client with system prompts for chains."""
    print("\n" + "=" * 70)
    print("Example 6: Client with System Prompt (for chains)")
    print("=" * 70)

    try:
        client = get_llm_client(LLMProvider.GROQ)
        print("✓ Groq client created")

        system_prompt = "You are an expert Python developer. Provide concise, accurate answers."
        user_prompt = "What are the best practices for Python function naming?"

        print(f"\nSystem prompt: {system_prompt}")
        print(f"User prompt: {user_prompt}")

        response = client.generate(user_prompt, system_prompt=system_prompt)
        print(f"\nResponse: {response}")

    except Exception as e:
        logger.error(f"System prompt example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


def example_provider_info():
    """Example: Getting provider information."""
    print("\n" + "=" * 70)
    print("Example 7: Provider Information")
    print("=" * 70)

    # List all available providers
    providers = list_available_providers()
    print(f"Available providers: {providers}")

    # Get info for each provider
    for provider in providers:
        try:
            info = get_provider_info(provider)
            print(f"\n{provider.upper()} Info:")
            for key, value in info.items():
                print(f"  {key}: {value}")
        except Exception as e:
            print(f"  Error getting {provider} info: {str(e)}")


def example_caching():
    """Example: Client caching behavior."""
    print("\n" + "=" * 70)
    print("Example 8: Client Caching")
    print("=" * 70)

    try:
        # Create first client
        client1 = get_llm_client(LLMProvider.GROQ, use_cache=True)
        print("✓ Created first Groq client (cached)")

        # Create second client with same config (should be cached)
        client2 = get_llm_client(LLMProvider.GROQ, use_cache=True)
        print("✓ Created second Groq client (should be from cache)")

        # Verify they are the same instance
        same_instance = client1 is client2
        print(f"  Same instance: {same_instance}")

        # Create without caching
        client3 = get_llm_client(LLMProvider.GROQ, use_cache=False)
        print("✓ Created third Groq client (without caching)")
        different_instance = client1 is not client3
        print(f"  Different instance: {different_instance}")

    except Exception as e:
        logger.error(f"Caching example failed: {str(e)}")
        print(f"✗ Error: {str(e)}")


if __name__ == "__main__":
    print("\nLLM Client Examples")
    print("=" * 70)

    # Run examples
    example_provider_info()  # Show available providers
    example_basic_groq()  # Basic Groq usage
    example_default_client()  # Default client
    example_custom_config()  # Custom configuration
    example_streaming()  # Streaming responses
    example_with_system_prompt()  # System prompts for chains
    example_caching()  # Caching behavior
    example_basic_ollama()  # Ollama (if available)

    print("\n" + "=" * 70)
    print("Examples completed!")
    print("=" * 70)
