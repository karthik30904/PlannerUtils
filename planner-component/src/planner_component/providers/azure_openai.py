from __future__ import annotations

import os
from typing import Any

from planner_component.providers.base import BaseProvider, ProviderError


class AzureOpenAIProvider(BaseProvider):
    """Azure OpenAI provider using deployment-oriented configuration."""

    def __init__(self, *, model: str | None = None, embedding_model: str | None = None, **kwargs: Any) -> None:
        super().__init__(model=model or os.getenv("AZURE_OPENAI_DEPLOYMENT"), **kwargs)
        self.embedding_model = embedding_model or os.getenv("AZURE_OPENAI_EMBEDDING_DEPLOYMENT") or self.model

    def _client(self) -> Any:
        try:
            from openai import AzureOpenAI
        except ImportError as exc:
            raise ProviderError("Install planner-component[azure] to use AzureOpenAIProvider.") from exc
        return AzureOpenAI(
            azure_endpoint=os.environ["AZURE_OPENAI_ENDPOINT"],
            api_key=os.environ["AZURE_OPENAI_API_KEY"],
            api_version=os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-15-preview"),
        )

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
