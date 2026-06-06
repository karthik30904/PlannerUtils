from __future__ import annotations

import os
from typing import Any

from planner_component.providers.base import BaseProvider, ProviderError


class OpenAIProvider(BaseProvider):
    """OpenAI provider for hosted planning and embeddings."""

    def __init__(self, *, model: str | None = None, embedding_model: str = "text-embedding-3-small", **kwargs: Any) -> None:
        super().__init__(model=model or os.getenv("OPENAI_MODEL") or "gpt-4o-mini", **kwargs)
        self.embedding_model = embedding_model

    def _client(self) -> Any:
        try:
            from openai import OpenAI
        except ImportError as exc:
            raise ProviderError("Install planner-component[azure] to use OpenAIProvider.") from exc
        return OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

    def generate(self, prompt: str, **kwargs: Any) -> str:
        response = self._client().chat.completions.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            timeout=self.timeout,
            **kwargs,
        )
        return response.choices[0].message.content or ""

    def embeddings(self, texts: list[str], **kwargs: Any) -> list[list[float]]:
        response = self._client().embeddings.create(model=self.embedding_model, input=texts, **kwargs)
        return [[float(x) for x in item.embedding] for item in response.data]
