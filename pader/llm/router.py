"""
Provider routing.

Selects a provider, and on failure falls back to the deterministic renderer — but records that it
did. Silent fallback is how a rule-generated section ends up filed under a model's name.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, Optional

from pader.llm.base import GenerationResult, LLMProvider
from pader.llm.offline import OfflineProvider

log = logging.getLogger(__name__)

PROVIDERS = ("groq", "offline")


def build_provider(kind: str, api_key: Optional[str] = None, model: Optional[str] = None) -> LLMProvider:
    kind = (kind or "offline").lower()
    if kind == "groq":
        from pader.llm.groq import GroqProvider
        return GroqProvider(api_key=api_key, model=model or "llama-3.3-70b-versatile")
    if kind == "offline":
        return OfflineProvider()
    raise ValueError(f"Unknown provider '{kind}'. Available: {', '.join(PROVIDERS)}")


class LLMRouter:
    """Primary provider with a recorded fallback to deterministic rendering."""

    def __init__(
        self,
        provider: str = "groq",
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        allow_fallback: bool = True,
    ):
        self.requested = provider
        self.allow_fallback = allow_fallback
        self.primary = build_provider(provider, api_key, model)
        self.fallback = OfflineProvider()

        if not self.primary.available():
            if not allow_fallback:
                raise RuntimeError(
                    f"Provider '{provider}' is not available and fallback is disabled."
                )
            log.warning("Provider '%s' unavailable; using deterministic renderer.", provider)

    @property
    def model(self) -> str:
        return self.primary.model

    def generate(self, task: str, system_instruction: str, evidence: Dict[str, Any]) -> GenerationResult:
        if self.primary.available():
            try:
                return self.primary.generate(task, system_instruction, evidence)
            except Exception as exc:                       # noqa: BLE001 — recorded, not swallowed
                if not self.allow_fallback:
                    raise
                log.warning("Provider '%s' failed (%s); falling back.", self.primary.name, exc)
                result = self.fallback.generate(task, system_instruction, evidence)
                result.fell_back = True
                result.error = str(exc)
                return result

        result = self.fallback.generate(task, system_instruction, evidence)
        result.fell_back = self.requested != "offline"
        if result.fell_back:
            result.error = f"provider '{self.requested}' unavailable"
        return result
