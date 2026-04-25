"""
Base LLM Adapter Interface.

Defines the standard interface for all LLM adapters with sync and async support.
"""

from abc import ABC, abstractmethod
from typing import AsyncIterator, Iterator, Optional


class BaseLLMAdapter(ABC):
    """
    Abstract base class for LLM adapters.

    Provides both synchronous and asynchronous interfaces for:
    - Text generation (invoke/ainvoke)
    - Streaming responses (stream/astream)
    - Resource cleanup (cleanup/acleanup)
    """

    @property
    def sync(self) -> bool:
        """Synchronous mode flag."""
        return True

    @property
    def async_mode(self) -> bool:
        """Asynchronous mode flag."""
        return False

    # ========================
    # Synchronous Methods
    # ========================

    @abstractmethod
    def invoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate text synchronously (blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message

        Returns:
            Generated text response

        Example:
            response = adapter.invoke("What is Python?")
        """
        pass

    @abstractmethod
    def stream(self, prompt: str, system_prompt: Optional[str] = None) -> Iterator[str]:
        """
        Stream text generation synchronously (blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message

        Yields:
            Streamed text chunks

        Example:
            for chunk in adapter.stream("Hello"):
                print(chunk, end="")
        """
        pass

    @abstractmethod
    def cleanup(self) -> None:
        """
        Synchronous cleanup of resources.

        Call when done with the adapter to release resources.

        Example:
            adapter.cleanup()
        """
        pass

    # ========================
    # Asynchronous Methods
    # ========================

    @abstractmethod
    async def ainvoke(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Generate text asynchronously (non-blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message

        Returns:
            Generated text response

        Example:
            response = await adapter.ainvoke("What is Python?")
        """
        pass

    @abstractmethod
    async def astream(self, prompt: str, system_prompt: Optional[str] = None) -> AsyncIterator[str]:
        """
        Stream text generation asynchronously (non-blocking).

        Args:
            prompt: User prompt/question
            system_prompt: Optional system message

        Yields:
            Streamed text chunks

        Example:
            async for chunk in adapter.astream("Hello"):
                print(chunk, end="")
        """
        pass

    @abstractmethod
    async def acleanup(self) -> None:
        """
        Asynchronous cleanup of resources.

        Call when done with the adapter to release resources asynchronously.

        Example:
            await adapter.acleanup()
        """
        pass

    # ========================
    # Backward Compatibility
    # ========================

    def generate(self, prompt: str, system_prompt: Optional[str] = None) -> str:
        """
        Backward compatible alias for invoke().

        Equivalent to: invoke(prompt, system_prompt)
        """
        return self.invoke(prompt, system_prompt)

    def __enter__(self):
        """Context manager entry."""
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit - cleanup resources."""
        self.cleanup()
        return False

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit - cleanup resources."""
        await self.acleanup()
        return False
