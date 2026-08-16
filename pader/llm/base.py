"""Provider interface."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class GenerationResult:
    """
    Generated text plus the provenance of how it was produced.

    `provider` records what *actually* generated the text, not what was requested. A section that
    fell back to the deterministic renderer must not be filed under the model's name — in a
    regulated artifact, who wrote a sentence is part of the record.
    """
    text: str
    provider: str
    model: str
    attempts: int = 1
    fell_back: bool = False
    error: Optional[str] = None


class LLMProvider(ABC):
    """A source of section prose given a system instruction and a scoped evidence packet."""

    name: str = "base"
    model: str = "n/a"

    @abstractmethod
    def generate(
        self,
        task: str,
        system_instruction: str,
        evidence: Dict[str, Any],
    ) -> GenerationResult:
        """Produce narrative text for one section."""

    def available(self) -> bool:
        """Whether this provider is usable right now (credentials present, SDK importable)."""
        return True
