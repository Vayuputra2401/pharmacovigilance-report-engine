"""Evaluation — gates and signals for judging generated reports at volume."""

from pader.evaluation.metrics import Gate, RunMetrics, aggregate, evaluate_run

__all__ = ["Gate", "RunMetrics", "aggregate", "evaluate_run"]
