from __future__ import annotations

import os
from typing import Any

from planner_component.providers.base import BaseProvider, ProviderError


class OllamaProvider(BaseProvider):
    """Local Ollama provider using qwen2.5:14b by default."""

    def __init__(self, *, model: str = "qwen2.5:14b", base_url: str | None = None, **kwargs: Any) -> None:
        super().__init__(model=model, **kwargs)
        self.base_url = (base_url or os.getenv("OLLAMA_BASE_URL") or "http://localhost:11434").rstrip("/")

    def generate(self, prompt: str, **kwargs: Any) -> str:
        try:
            import httpx
        except ImportError as exc:
            raise ProviderError("Install planner-component[ollama] to use OllamaProvider.") from exc
        payload = {"model": self.model, "prompt": prompt, "stream": False, **kwargs}
        response = httpx.post(f"{self.base_url}/api/generate", json=payload, timeout=self.timeout)
        response.raise_for_status()
        return str(response.json().get("response", ""))

    def embeddings(self, texts: list[str], **kwargs: Any) -> list[list[float]]:
        try:
            import httpx
        except ImportError as exc:
            raise ProviderError("Install planner-component[ollama] to use OllamaProvider.") from exc
        vectors: list[list[float]] = []
        for text in texts:
            payload = {"model": self.model, "prompt": text, **kwargs}
            response = httpx.post(f"{self.base_url}/api/embeddings", json=payload, timeout=self.timeout)
            response.raise_for_status()
            vectors.append([float(x) for x in response.json().get("embedding", [])])
        return vectors
