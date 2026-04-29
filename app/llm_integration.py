"""Minimal LLM client abstraction used by orchestration/memory modules."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.config import get_settings


@dataclass
class LLMClient:
    """Simple async LLM wrapper with safe fallback behavior."""

    model_name: str
    api_key: Optional[str] = None

    async def call_llm(self, prompt: str) -> str:
        # Keep this lightweight and non-network-dependent by default.
        # If no provider key is configured, return a deterministic summary-ish fallback.
        if not self.api_key:
            compact = " ".join(prompt.split())
            return compact[:300] if compact else ""

        # Import lazily so environments without openai package still run fallback mode.
        try:
            from openai import AsyncOpenAI
        except Exception:
            compact = " ".join(prompt.split())
            return compact[:300] if compact else ""

        client = AsyncOpenAI(api_key=self.api_key)
        response = await client.chat.completions.create(
            model=self.model_name,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.2,
        )
        return response.choices[0].message.content or ""


_llm_client: Optional[LLMClient] = None


def get_llm_client() -> LLMClient:
    """Get shared LLM client instance."""
    global _llm_client
    if _llm_client is None:
        settings = get_settings()
        _llm_client = LLMClient(
            model_name=settings.MODEL_NAME,
            api_key=settings.OPENAI_API_KEY or None,
        )
    return _llm_client
