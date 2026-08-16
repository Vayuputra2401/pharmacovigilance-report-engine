"""
Deterministic analysis layer.

Importing this package registers every analysis with the registry. `pader.analysis.core` and
`pader.analysis.quality` are imported for their decorator side effects — adding a new analysis
module means adding one import here and nothing else.
"""

from pader.analysis import core, quality  # noqa: F401  (registration side effects)
from pader.analysis.registry import (
    AnalysisContext,
    AnalysisSpec,
    CircularDependencyError,
    UnknownAnalysisError,
    analysis,
    available,
    describe,
    get,
    resolve,
)

__all__ = [
    "AnalysisContext", "AnalysisSpec", "CircularDependencyError", "UnknownAnalysisError",
    "analysis", "available", "describe", "get", "resolve",
]
