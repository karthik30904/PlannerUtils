from __future__ import annotations

import abc
import asyncio
import json
from typing import Any


class ProviderError(RuntimeError):
    """Raised when a provider cannot generate a valid response."""


class BaseProvider(abc.ABC):
    """Common interface for LLM and embedding providers."""

    def __init__(self, *, model: str | None = None, timeout: float = 30.0, retries: int = 2) -> None:
        self.model = model
        self.timeout = timeout
        self.retries = retries

    @abc.abstractmethod
    def generate(self, prompt: str, **kwargs: Any) -> str:
        """Generate text from a prompt."""

    def generate_json(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        """Generate JSON, accepting fenced or plain JSON payloads."""
        text = self.generate(prompt, **kwargs).strip()
        if text.startswith("```"):
            text = text.strip("`")
            if text.lower().startswith("json"):
                text = text[4:].strip()
        try:
            value = json.loads(text)
        except json.JSONDecodeError as exc:
            raise ProviderError(f"Provider returned invalid JSON: {text[:200]}") from exc
        if not isinstance(value, dict):
            raise ProviderError("Provider JSON response must be an object.")
        return value

    @abc.abstractmethod
    def embeddings(self, texts: list[str], **kwargs: Any) -> list[list[float]]:
        """Generate embeddings for semantic cache lookup."""

    async def agenerate(self, prompt: str, **kwargs: Any) -> str:
        return await asyncio.to_thread(self.generate, prompt, **kwargs)

    async def agenerate_json(self, prompt: str, **kwargs: Any) -> dict[str, Any]:
        return await asyncio.to_thread(self.generate_json, prompt, **kwargs)

    async def aembeddings(self, texts: list[str], **kwargs: Any) -> list[list[float]]:
        return await asyncio.to_thread(self.embeddings, texts, **kwargs)
