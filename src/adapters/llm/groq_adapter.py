"""
Groq LLM Adapter.

Provides a unified interface to interact with Groq's fast inference API.
Groq offers free tier for multiple open-source models like Mixtral, Llama2, etc.

Features:
    - Synchronous and asynchronous support
    - Streaming and non-streaming modes
    - Context manager support
    - LangChain compatible

Reference: https://console.groq.com/
"""

import asyncio
from typing import AsyncIterator, Iterator, Optional

from src.adapters.llm.base import BaseLLMAdapter
from src.core import settings
from src.core.logging_config import get_logger

logger = get_logger(__name__)


class GroqLLMAdapter(BaseLLMAdapter):
    """
    Adapter for Groq's LLM API with sync and async support.

    Features:
        - Free tier available
        - Fast inference
        - Multiple open-source models
        - Sync/async methods: invoke/ainvoke, stream/astream
        - Context manager support
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
    ):
        """
        Initialize Groq LLM Adapter.

        Args:
            api_key: Groq API key (defaults to GROQ_API_KEY from settings)
            model: Model name (defaults to GROQ_MODEL from settings)
            temperature: Sampling temperature (defaults to GROQ_TEMPERATURE from settings)
            max_tokens: Maximum tokens in response (defaults to GROQ_MAX_TOKENS from settings)
        """
        self.api_key = api_key or settings.GROQ_API_KEY
        self.model = model or settings.GROQ_MODEL
        self.temperature = temperature or settings.GROQ_TEMPERATURE
        self.max_tokens = max_tokens or settings.GROQ_MAX_TOKENS

        if not self.api_key:
            logger.warning("Groq API key not configured. Set GROQ_API_KEY in .env")
            raise ValueError("GROQ_API_KEY is required but not set")

        # Lazy import to avoid dependency if not used
        try:
            from groq import Groq

            self.client = Groq(api_key=self.api_key)
            logger.info(f"Groq LLM adapter initialized with model: {self.model}")
        except ImportError:
            logger.error("groq package not installed. Install with: pip install groq")
            raise

    @property
    def sync(self) -> bool:
        """Groq adapter supports synchronous operations."""
        return True

    @property
    def async_mode(self) -> bool:
        """Groq adapter supports asynchronous operations."""
        return True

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
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            generated_text = response.choices[0].message.content
            logger.debug(f"Generated text from Groq: {len(generated_text)} chars")
            return generated_text

        except Exception as e:
            logger.error(f"Error generating text with Groq: {str(e)}")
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
            messages = []

            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})

            messages.append({"role": "user", "content": prompt})

            with self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=self.temperature,
                max_tokens=self.max_tokens,
                stream=True,
            ) as response:
                for chunk in response:
                    if chunk.choices[0].delta.content:
                        yield chunk.choices[0].delta.content

        except Exception as e:
            logger.error(f"Error streaming text with Groq: {str(e)}")
            raise

    def cleanup(self) -> None:
        """Clean up Groq client resources."""
        try:
            if hasattr(self.client, "close"):
                self.client.close()
            logger.debug("Groq adapter cleaned up")
        except Exception as e:
            logger.warning(f"Error during Groq cleanup: {str(e)}")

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
        """Asynchronously clean up Groq client resources."""
        try:
            # Run sync cleanup in thread pool
            loop = asyncio.get_event_loop()
            await loop.run_in_executor(None, self.cleanup)
        except Exception as e:
            logger.warning(f"Error during async cleanup: {str(e)}")

    def get_info(self) -> dict:
        """Get adapter information."""
        return {
            "name": "Groq",
            "model": self.model,
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
            "provider": "Groq Inc.",
            "free_tier": True,
            "sync": self.sync,
            "async": self.async_mode,
        }
