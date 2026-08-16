"""
Groq provider.

The evidence packet is serialised into the system message as the sole permitted source of figures.
Temperature is low but not zero: the model's job is phrasing and emphasis, and the numbers are
verified downstream regardless of what it produces.
"""

from __future__ import annotations

import json
import os
import time
from typing import Any, Dict, Optional

from pader.llm.base import GenerationResult, LLMProvider

_ENVELOPE = """{instruction}

EVIDENCE PACKET — the only permitted source of figures for this section:
```json
{evidence}
```

Constraints:
- Every number you write must appear in, or be directly derivable from, the packet above.
- If the packet does not contain something the section would normally state, say that it is not
  available in the supplied data. Do not estimate, infer or supply it from prior knowledge.
- Report observations and derived analysis. Do not assert causation, confirmed safety signals,
  incidence rates, or the absence of safety concerns.
- Formal regulatory register. No conversational framing, no closing pleasantries."""


class GroqProvider(LLMProvider):
    name = "groq"

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: str = "llama-3.3-70b-versatile",
        temperature: float = 0.15,
        max_tokens: int = 2000,
        max_retries: int = 3,
        backoff_seconds: float = 2.0,
    ):
        self.api_key = api_key or os.environ.get("GROQ_API_KEY", "")
        self.model = model
        self.temperature = temperature
        self.max_tokens = max_tokens
        self.max_retries = max_retries
        self.backoff_seconds = backoff_seconds
        self._client = None

        if self.api_key:
            try:
                from groq import Groq
                self._client = Groq(api_key=self.api_key)
            except ImportError as exc:
                raise RuntimeError(
                    "GROQ_API_KEY is set but the `groq` package is not installed. "
                    "Run: pip install groq"
                ) from exc

    def available(self) -> bool:
        return self._client is not None

    def generate(self, task: str, system_instruction: str, evidence: Dict[str, Any]) -> GenerationResult:
        if not self._client:
            raise RuntimeError(
                "Groq provider unavailable: GROQ_API_KEY is not set. "
                "Set it in .env, or run with --provider offline."
            )

        system = _ENVELOPE.format(
            instruction=system_instruction.strip(),
            evidence=json.dumps(evidence, indent=2, default=str),
        )

        last_error: Optional[Exception] = None
        for attempt in range(1, self.max_retries + 1):
            try:
                completion = self._client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system},
                        {"role": "user", "content": task},
                    ],
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                )
                return GenerationResult(
                    text=completion.choices[0].message.content.strip(),
                    provider=self.name,
                    model=self.model,
                    attempts=attempt,
                )
            except Exception as exc:                       # noqa: BLE001 — surfaced below
                last_error = exc
                if attempt < self.max_retries:
                    time.sleep(self.backoff_seconds * attempt)

        raise RuntimeError(
            f"Groq generation failed after {self.max_retries} attempts: {last_error}"
        ) from last_error
