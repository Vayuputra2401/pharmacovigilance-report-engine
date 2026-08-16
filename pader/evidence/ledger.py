"""
Fact ledger.

Flattens an evidence packet into an addressable index of every value the system actually knows,
so a numeral appearing in generated prose can be resolved back to the analysis output that
produced it — or flagged as unsupported.

    summary_stats.total_cases                     -> 1024
    reaction_analysis.by_case.Acute kidney injury -> 13

A numeral resolves if it is:

  1. the exact value of a fact;
  2. a percentage of one fact over a plausible denominator, *recomputed and checked* here;
  3. the sum of a dict-valued fact's values;
  4. a component of a date-valued fact (so "December 27, 2024" resolves);
  5. a constant the report config explicitly allows (regulatory citations such as 21 CFR 314.80).

Derivations are deliberately narrow. An over-permissive resolver reintroduces the problem it
exists to catch, so percentages only resolve against denominators that look like totals, and no
arbitrary arithmetic between fact pairs is attempted.
"""

from __future__ import annotations

import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Any, Dict, Iterable, List, Optional, Tuple

# Leaf keys that may act as a percentage denominator.
_DENOMINATOR_SUFFIXES = ("_cases", "_count", "_rows", "_occurrences", "_pairs", "_size")
_DENOMINATOR_NAMES = {"total", "total_cases", "total_rows", "reported_count", "months_covered"}

# Keys whose values are prose, not data — excluded from the numeric index.
_ANNOTATION_KEYS = {"_note", "_unit", "_soc_available"}

_NUMERAL = re.compile(r"\d[\d,]*(?:\.\d+)?%?")
_ISO_DATE = re.compile(r"^(\d{4})-(\d{2})-(\d{2})$")
_ISO_MONTH = re.compile(r"^(\d{4})-(\d{2})$")
_COMPACT_DATE = re.compile(r"^(\d{4})(\d{2})(\d{2})$")


def _normalise(token: str) -> Optional[float]:
    """'1,024' -> 1024.0 ; '99.9%' -> 99.9 ; 'abc' -> None"""
    cleaned = token.replace(",", "").rstrip("%").strip()
    if not cleaned:
        return None
    try:
        return float(cleaned)
    except ValueError:
        return None


def _key(value: float) -> str:
    """Canonical key so 1024, 1024.0 and '1,024' collapse to one bucket."""
    return f"{value:.4f}".rstrip("0").rstrip(".")


def flatten(packet: Any, prefix: str = "") -> Dict[str, Any]:
    """Depth-first flattening of a nested packet into dotted paths."""
    flat: Dict[str, Any] = {}

    if isinstance(packet, dict):
        for key, value in packet.items():
            if key in _ANNOTATION_KEYS:
                continue
            flat.update(flatten(value, f"{prefix}.{key}" if prefix else str(key)))
    elif isinstance(packet, (list, tuple)):
        for idx, value in enumerate(packet):
            flat.update(flatten(value, f"{prefix}[{idx}]"))
    else:
        flat[prefix] = packet

    return flat


@dataclass
class Resolution:
    """How a numeral was supported."""
    numeral: str
    value: float
    kind: str                       # exact | percentage | sum | date-part | allowed-constant
    paths: List[str] = field(default_factory=list)
    explanation: str = ""

    @property
    def supported(self) -> bool:
        return bool(self.paths) or self.kind == "allowed-constant"


class FactLedger:
    """An addressable index over one scoped evidence packet."""

    def __init__(self, packet: Dict[str, Any], allowed_constants: Iterable[float] = ()):
        self.packet = packet
        self.facts: Dict[str, Any] = flatten(packet)
        self.allowed_constants = {_key(float(c)) for c in allowed_constants}

        self._by_value: Dict[str, List[str]] = defaultdict(list)
        self._numeric: Dict[str, float] = {}
        self._denominators: Dict[str, float] = {}

        self._index()

    # -- indexing -------------------------------------------------------------------

    def _index(self) -> None:
        for path, value in self.facts.items():
            if isinstance(value, bool) or value is None:
                continue

            if isinstance(value, (int, float)):
                number = float(value)
                self._numeric[path] = number
                self._by_value[_key(number)].append(path)
                if self._is_denominator(path):
                    self._denominators[path] = number
            elif isinstance(value, str):
                self._index_text(path, value)

            # Dict keys become path segments during flattening — month labels, band labels such as
            # "Adult (18-64)", Preferred Terms and identifiers all arrive this way, so the trailing
            # segment is indexed too, including numerals embedded in it.
            self._index_text(f"{path}#key", path.rsplit(".", 1)[-1])

        # Sums of dict-valued facts (e.g. the total of an outcomes breakdown).
        for group, total in self._group_sums().items():
            self._by_value[_key(total)].append(f"{group}#sum")
            self._denominators[f"{group}#sum"] = total

    def _index_text(self, path: str, raw: str, embedded: bool = True) -> None:
        """
        Index a string-valued fact.

        Strings in a packet carry real evidence: case identifiers, compact dates, month labels, and
        counts written into a data-quality finding's own text. A numeral that appears verbatim in
        the packet is supported *by* the packet — that is the whole standard being applied — so it
        is indexed. A numeral that appears nowhere still fails.
        """
        text = raw.strip()
        if not text:
            return

        for pattern, labels in (
            (_ISO_DATE, ("year", "month", "day")),
            (_COMPACT_DATE, ("year", "month", "day")),
            (_ISO_MONTH, ("year", "month")),
        ):
            match = pattern.match(text)
            if match:
                self._by_value[_key(float(text.replace("-", "")))].append(f"{path}#date")
                for part, label in zip(match.groups(), labels):
                    self._by_value[_key(float(part))].append(f"{path}#{label}")
                return

        whole = _normalise(text)
        if whole is not None:
            self._by_value[_key(whole)].append(path)
            return

        if embedded:
            for token in _NUMERAL.findall(text):
                number = _normalise(token)
                if number is not None:
                    self._by_value[_key(number)].append(f"{path}#embedded")

    def _group_sums(self) -> Dict[str, float]:
        groups: Dict[str, float] = defaultdict(float)
        members: Dict[str, int] = defaultdict(int)
        for path, number in self._numeric.items():
            if "." not in path:
                continue
            parent = path.rsplit(".", 1)[0]
            groups[parent] += number
            members[parent] += 1
        return {g: total for g, total in groups.items() if members[g] > 1}

    @staticmethod
    def _is_denominator(path: str) -> bool:
        leaf = path.rsplit(".", 1)[-1]
        return leaf in _DENOMINATOR_NAMES or leaf.endswith(_DENOMINATOR_SUFFIXES)

    # -- resolution -----------------------------------------------------------------

    def resolve(self, token: str) -> Resolution:
        """Resolve a numeral from generated prose against the ledger."""
        value = _normalise(token)
        if value is None:
            return Resolution(token, 0.0, "unparseable")

        key = _key(value)

        if key in self._by_value:
            paths = self._by_value[key]
            kind = "sum" if all(p.endswith("#sum") for p in paths) else (
                "date-part" if all("#" in p for p in paths) else "exact"
            )
            return Resolution(token, value, kind, list(paths),
                              f"matches {paths[0]}" + (f" (+{len(paths) - 1} more)" if len(paths) > 1 else ""))

        if key in self.allowed_constants:
            return Resolution(token, value, "allowed-constant", [],
                              "declared in report config as a permitted constant")

        derived = self._as_percentage(value)
        if derived:
            numerator, denominator, pct = derived
            return Resolution(
                token, value, "percentage", [numerator, denominator],
                f"{self._numeric[numerator]:g} / {self._denominators[denominator]:g} = {pct:g}%",
            )

        return Resolution(token, value, "unsupported")

    def _as_percentage(self, target: float) -> Optional[Tuple[str, str, float]]:
        """Recompute candidate percentages and return the first that matches the target."""
        if not 0.0 <= target <= 100.0:
            return None
        for denom_path, denom in self._denominators.items():
            if denom <= 0:
                continue
            for num_path, num in self._numeric.items():
                if num > denom:
                    continue
                pct = num / denom * 100
                if abs(pct - target) < 0.05 or round(pct, 1) == target or round(pct) == target:
                    return num_path, denom_path, round(pct, 1)
        return None

    # -- reporting ------------------------------------------------------------------

    def numerals(self, text: str) -> List[str]:
        return _NUMERAL.findall(text)

    def value_at(self, path: str) -> Any:
        return self.facts.get(path.split("#")[0])

    def __len__(self) -> int:
        return len(self.facts)

    def __repr__(self) -> str:
        return f"<FactLedger facts={len(self.facts)} numeric={len(self._numeric)}>"
