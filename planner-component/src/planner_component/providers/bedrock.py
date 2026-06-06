from __future__ import annotations

import json
import os
from typing import Any

from planner_component.providers.base import BaseProvider, ProviderError


class BedrockProvider(BaseProvider):
    """AWS Bedrock provider with Claude message payload support."""

    def __init__(self, *, model: str | None = None, embedding_model: str = "amazon.titan-embed-text-v2:0", **kwargs: Any) -> None:
        super().__init__(model=model or os.getenv("BEDROCK_MODEL_ID") or "anthropic.claude-3-haiku-20240307-v1:0", **kwargs)
        self.embedding_model = embedding_model
        self.region = os.getenv("AWS_REGION", "us-east-1")

    def _client(self) -> Any:
        try:
            import boto3
        except ImportError as exc:
            raise ProviderError("Install planner-component[bedrock] to use BedrockProvider.") from exc
        return boto3.client("bedrock-runtime", region_name=self.region)

    def generate(self, prompt: str, **kwargs: Any) -> str:
        body = {
            "anthropic_version": "bedrock-2023-05-31",
            "max_tokens": kwargs.pop("max_tokens", 2000),
            "messages": [{"role": "user", "content": [{"type": "text", "text": prompt}]}],
            **kwargs,
        }
        response = self._client().invoke_model(modelId=self.model, body=json.dumps(body))
        payload = json.loads(response["body"].read())
        content = payload.get("content", [])
        return "".join(part.get("text", "") for part in content)

    def embeddings(self, texts: list[str], **kwargs: Any) -> list[list[float]]:
        vectors: list[list[float]] = []
        for text in texts:
            body = json.dumps({"inputText": text, **kwargs})
            response = self._client().invoke_model(modelId=self.embedding_model, body=body)
            payload = json.loads(response["body"].read())
            vectors.append([float(x) for x in payload.get("embedding", [])])
        return vectors
