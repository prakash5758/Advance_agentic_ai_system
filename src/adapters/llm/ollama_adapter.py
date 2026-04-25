"""
Ollama LLM Adapter.

Provides a unified interface to interact with Ollama's local LLM models.
Ollama is completely free and open-source, runs locally without internet.

Features:
    - Synchronous and asynchronous support
    - Streaming and non-streaming modes
    - Context manager support
    - LangChain compatible

Reference: https://ollama.ai/
"""

import asyncio
import json
from typing import AsyncIterator, Iterator, Optional

import requests

from src.adapters.llm.base import BaseLLMAdapter
from src.core import settings
from src.core.logging_config import get_logger

logger = get_logger(__name__)


class OllamaLLMAdapter(BaseLLMAdapter):
    """
    Adapter for Ollama's local LLM API with sync and async support.

    Features:
        - Completely free and open-source
        - Runs locally without internet
        - No API keys required
        - Multiple model support
        - Sync/async methods: invoke/ainvoke, stream/astream
        - Context manager support
    """

    def __init__(
        self,
        base_url: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        timeout: Optional[int] = None,
    ):
        """
        Initialize Ollama LLM Adapter.

        Args:
            base_url: Ollama server URL (defaults to OLLAMA_BASE_URL from settings)
            model: Model name (defaults to OLLAMA_MODEL from settings)
            temperature: Sampling temperature (defaults to GROQ_TEMPERATURE from settings)
            timeout: Request timeout in seconds (defaults to OLLAMA_TIMEOUT from settings)
        """
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")
        self.model = model or settings.OLLAMA_MODEL
        self.temperature = temperature or settings.GROQ_TEMPERATURE
        self.timeout = timeout or settings.OLLAMA_TIMEOUT

        logger.info(f"Ollama LLM adapter initialized with model: {self.model}")

    @property
    def sync(self) -> bool:
        """Ollama adapter supports synchronous operations."""
        return True

    @property
    def async_mode(self) -> bool:
        """Ollama adapter supports asynchronous operations."""
        return True

    def _check_connection(self) -> bool:
        """Check if Ollama server is running and accessible."""
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            return response.status_code == 200
        except Exception as e:
            logger.error(f"Cannot connect to Ollama server at {self.base_url}: {str(e)}")
            return False

    # ========================
    # Synchronous Methods
    # ========================

    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate text synchronously (blocking call).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message for context

        Returns:
            Generated text response

        Example:
            response = adapter.invoke("What is AI?")
        """
        try:
            if not self._check_connection():
                raise ConnectionError(
                    f"Cannot connect to Ollama at {self.base_url}. "
                    "Ensure Ollama is running: ollama serve"
                )

            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "temperature": self.temperature,
                "stream": False,
            }

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                timeout=self.timeout,
            )
            response.raise_for_status()

            result = response.json()
            generated_text = result.get("response", "")
            logger.debug(f"Generated text from Ollama: {len(generated_text)} chars")
            return generated_text

        except Exception as e:
            logger.error(f"Error generating text with Ollama: {str(e)}")
            raise

    def stream(self, prompt: str, system_prompt: Optional[str] = None) -> Iterator[str]:
        """
        Stream text generation synchronously (blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message for context

        Yields:
            Streamed text chunks

        Example:
            for chunk in adapter.stream("Hello"):
                print(chunk, end="")
        """
        try:
            if not self._check_connection():
                raise ConnectionError(
                    f"Cannot connect to Ollama at {self.base_url}. "
                    "Ensure Ollama is running: ollama serve"
                )

            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"

            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "temperature": self.temperature,
                "stream": True,
            }

            response = requests.post(
                f"{self.base_url}/api/generate",
                json=payload,
                stream=True,
                timeout=self.timeout,
            )
            response.raise_for_status()

            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    if data.get("response"):
                        yield data["response"]

        except Exception as e:
            logger.error(f"Error streaming text with Ollama: {str(e)}")
            raise

    def cleanup(self) -> None:
        """Clean up Ollama adapter resources."""
        try:
            # Ollama uses HTTP, no explicit cleanup needed
            logger.debug("Ollama adapter cleaned up")
        except Exception as e:
            logger.warning(f"Error during Ollama cleanup: {str(e)}")

    # ========================
    # Asynchronous Methods
    # ========================

    async def ainvoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate text asynchronously (non-blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message for context

        Returns:
            Generated text response

        Example:
            response = await adapter.ainvoke("What is AI?")
        """
        try:
            # Run sync operation in thread pool to avoid blocking
            loop = asyncio.get_event_loop()
            return await loop.run_in_executor(None, self.invoke, prompt, system_prompt)
        except Exception as e:
            logger.error(f"Error in async invoke: {str(e)}")
            raise

    async def astream(self, prompt: str, system_prompt: Optional[str] = None) -> AsyncIterator[str]:
        """
        Stream text generation asynchronously (non-blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message for context

        Yields:
            Streamed text chunks asynchronously

        Example:
            async for chunk in adapter.astream("Hello"):
                print(chunk, end="")
        """
        try:
            # Run sync streaming in thread pool
            loop = asyncio.get_event_loop()
            stream_iterator = await loop.run_in_executor(None, self.stream, prompt, system_prompt)
            for chunk in stream_iterator:
                yield chunk
        except Exception as e:
            logger.error(f"Error in async stream: {str(e)}")
            raise

    async def acleanup(self) -> None:
        """Asynchronously clean up Ollama adapter resources."""
        try:
            # Run sync cleanup in thread pool
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.cleanup)
        except Exception as e:
            logger.warning(f"Error during async cleanup: {str(e)}")

    def list_models(self) -> list[str]:
        """
        List available models in Ollama.

        Returns:
            List of available model names
        """
        try:
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()
            models = response.json().get("models", [])
            model_names = [m["name"] for m in models]
            logger.debug(f"Available Ollama models: {model_names}")
            return model_names
        except Exception as e:
            logger.error(f"Error listing Ollama models: {str(e)}")
            return []

    def get_info(self) -> dict:
        """Get adapter information."""
        return {
            "name": "Ollama",
            "model": self.model,
            "temperature": self.temperature,
            "base_url": self.base_url,
            "provider": "Ollama Community",
            "free_tier": True,
            "local": True,
            "sync": self.sync,
            "async": self.async_mode,
        }
