from __future__ import annotations

from typing import Any

from config.settings import GROQ_API_KEY, LLM_MODEL, LLM_PROVIDER
from clients.groq_client import groq_client


class LLMClient:
    def __init__(self):
        self.provider = (LLM_PROVIDER or "groq").strip().lower()
        self.model = LLM_MODEL or "llama-3.3-70b-versatile"

    def create_completion(
        self,
        *,
        messages: list[dict[str, Any]] | None = None,
        prompt: str | None = None,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
        response_format: Any | None = None,
        **kwargs: Any,
    ):
        """Create a chat completion using the configured LLM provider and model."""

        if prompt is not None and messages is None:
            messages = [{"role": "user", "content": prompt}]

        if messages is None:
            raise ValueError("Either messages or prompt must be provided")

        model_name = model or self.model

        if self.provider == "groq":
            if not GROQ_API_KEY:
                raise RuntimeError("GROQ_API_KEY is not configured")

            return groq_client.chat.completions.create(
                model=model_name,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
                response_format=response_format,
                **kwargs,
            )

        raise ValueError(f"Unsupported LLM provider: {self.provider}")


llm_client = LLMClient()
