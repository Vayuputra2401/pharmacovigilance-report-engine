"""
Evidence packet assembly and provenance.

A packet is the complete set of analysis outputs for a report run. A *scoped* packet is the subset
one section declared it needs — that subset, and nothing else, is what the model is shown.

Provenance travels with the packet: dataset hash, analysis inputs, prompt version, model. A report
that cannot say which dataset and which prompt produced it is not auditable.
"""

from __future__ import annotations

import datetime as _dt
import hashlib
import json
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List


def dataset_fingerprint(filepath: str) -> str:
    """SHA-256 of the raw dataset bytes. Same bytes in, same fingerprint out."""
    digest = hashlib.sha256()
    with open(filepath, "rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def analysis_fingerprint(results: Dict[str, Any]) -> str:
    """
    SHA-256 over the computed analyses.

    Two runs on the same dataset with the same config must produce the same fingerprint. This is
    the reproducibility gate: if it moves, something non-deterministic entered the analysis layer.
    """
    canonical = json.dumps(results, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


@dataclass
class Provenance:
    dataset_path: str
    dataset_sha256: str
    analysis_sha256: str
    report_type: str
    config_version: str
    prompt_version: str
    model: str
    provider: str
    generated_at: str = field(default_factory=lambda: _dt.datetime.now().astimezone().isoformat(timespec="seconds"))

    def as_dict(self) -> Dict[str, Any]:
        return dict(self.__dict__)

    def short(self) -> Dict[str, str]:
        return {
            "dataset": f"sha256:{self.dataset_sha256[:12]}",
            "analyses": f"sha256:{self.analysis_sha256[:12]}",
            "prompts": self.prompt_version,
            "model": self.model,
            "provider": self.provider,
            "generated": self.generated_at,
        }


@dataclass
class EvidencePacket:
    """All analysis results for a run, plus the provenance that produced them."""
    results: Dict[str, Any]
    provenance: Provenance

    def scope(self, required: Iterable[str]) -> Dict[str, Any]:
        """
        The subset a section declared it needs.

        Anything absent from `required` is not sent to the model. This is the whole point of the
        packet: the model cannot cite a figure it was never shown, and cannot be distracted by one.
        """
        missing = [name for name in required if name not in self.results]
        if missing:
            raise KeyError(f"Section requires un-computed analyses: {missing}")
        return {name: self.results[name] for name in required}

    def available(self) -> List[str]:
        return sorted(self.results)

    def as_dict(self) -> Dict[str, Any]:
        return {"provenance": self.provenance.as_dict(), "results": self.results}
