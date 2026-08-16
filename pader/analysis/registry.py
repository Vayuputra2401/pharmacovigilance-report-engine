"""
Analysis registry.

This is the seam that makes a new report type a configuration change rather than a code change.

Analyses register themselves by name. Report configs (`pader/config/reports/*.yaml`) name the
analyses each section needs. The pipeline resolves those names against this registry and computes
*only* what was asked for. Nothing in the pipeline knows what analyses exist, and nothing in an
analysis knows what report it is serving.

Adding an analysis:      write a function, decorate it with @analysis("name").
Adding a report type:    write a YAML file naming existing analyses.
Neither touches the orchestrator.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Tuple

import pandas as pd


class UnknownAnalysisError(KeyError):
    """Raised when a report config names an analysis that is not registered."""


class CircularDependencyError(RuntimeError):
    """Raised when analysis dependencies form a cycle."""


@dataclass(frozen=True)
class AnalysisSpec:
    """A registered analysis: a pure function from context to a JSON-serialisable dict."""
    name: str
    fn: Callable[["AnalysisContext"], Any]
    depends_on: Tuple[str, ...] = ()
    description: str = ""


@dataclass
class AnalysisContext:
    """
    Everything an analysis is allowed to see.

    `raw_df` is row-level (one row per reaction line). `case_df` is deduplicated to one row per
    `safetyreportid`. Which one an analysis uses determines whether its counts are reaction-level
    or case-level — that choice is made explicitly in each analysis and stated in its output.
    """
    raw_df: pd.DataFrame
    case_df: pd.DataFrame
    product: Dict[str, Any]
    results: Dict[str, Any]          # outputs of already-computed dependencies

    def require(self, name: str) -> Any:
        """Fetch the output of a declared dependency."""
        if name not in self.results:
            raise UnknownAnalysisError(
                f"'{name}' was requested but not declared in depends_on"
            )
        return self.results[name]


_REGISTRY: Dict[str, AnalysisSpec] = {}


def analysis(name: str, depends_on: Iterable[str] = (), description: str = ""):
    """Register a function as a named analysis."""
    def decorator(fn: Callable[[AnalysisContext], Any]):
        if name in _REGISTRY:
            raise ValueError(f"Analysis '{name}' is already registered")
        _REGISTRY[name] = AnalysisSpec(
            name=name,
            fn=fn,
            depends_on=tuple(depends_on),
            description=description or (fn.__doc__ or "").strip().split("\n")[0],
        )
        return fn
    return decorator


def get(name: str) -> AnalysisSpec:
    if name not in _REGISTRY:
        raise UnknownAnalysisError(
            f"Unknown analysis '{name}'. Registered: {sorted(_REGISTRY)}"
        )
    return _REGISTRY[name]


def available() -> List[str]:
    """Every registered analysis name. Used by the CLI's `analyses` command."""
    return sorted(_REGISTRY)


def describe() -> Dict[str, str]:
    return {n: s.description for n, s in sorted(_REGISTRY.items())}


def _order(required: Iterable[str]) -> List[str]:
    """Depth-first topological sort over declared dependencies."""
    ordered: List[str] = []
    visiting: set = set()
    done: set = set()

    def visit(name: str, trail: Tuple[str, ...]) -> None:
        if name in done:
            return
        if name in visiting:
            raise CircularDependencyError(
                f"Circular analysis dependency: {' -> '.join(trail + (name,))}"
            )
        visiting.add(name)
        for dep in get(name).depends_on:
            visit(dep, trail + (name,))
        visiting.discard(name)
        done.add(name)
        ordered.append(name)

    for n in required:
        visit(n, ())
    return ordered


def resolve(
    required: Iterable[str],
    raw_df: pd.DataFrame,
    case_df: pd.DataFrame,
    product: Dict[str, Any],
) -> Dict[str, Any]:
    """
    Compute the requested analyses and their transitive dependencies, once each.

    Returns a dict keyed by analysis name. Only requested/depended-upon analyses run — a report
    that never asks for monthly trends never pays for them.
    """
    required = list(dict.fromkeys(required))
    results: Dict[str, Any] = {}
    ctx = AnalysisContext(raw_df=raw_df, case_df=case_df, product=product, results=results)

    for name in _order(required):
        results[name] = get(name).fn(ctx)

    return results
