"""LLM provider abstraction, routing and deterministic fallback."""

from pader.llm.base import GenerationResult, LLMProvider
from pader.llm.offline import OfflineProvider
from pader.llm.router import PROVIDERS, LLMRouter, build_provider

__all__ = [
    "GenerationResult", "LLMProvider", "OfflineProvider",
    "PROVIDERS", "LLMRouter", "build_provider",
]
