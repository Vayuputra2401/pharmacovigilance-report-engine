"""
Command line interface.

    python -m pader generate --dataset data/icsr.csv
    python -m pader generate --report-type psur --provider offline
    python -m pader prompt narrative_summary          # exactly what the model is sent
    python -m pader analyses                          # what the registry knows
    python -m pader report-types                      # what configs exist
"""

from __future__ import annotations

import argparse
import json
import logging
import os
import sys
from typing import List, Optional

from pader import __version__
from pader.analysis import describe
from pader.config.settings import (
    DEFAULT_MODEL,
    DEFAULT_PRODUCT,
    DEFAULT_PROVIDER,
    DEFAULT_REPORT_TYPE,
    OUTPUT_DIR,
    ConfigError,
    available_products,
    available_report_types,
    load_report_config,
    resolve_dataset,
)
from pader.generation import ReportPipeline
from pader.render import FORMATS, ExportBlocked, export

GREEN, RED, YELLOW, DIM, RESET = "\033[32m", "\033[31m", "\033[33m", "\033[2m", "\033[0m"


def _colour(enabled: bool):
    if enabled and sys.stdout.isatty():
        return GREEN, RED, YELLOW, DIM, RESET
    return "", "", "", "", ""


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="pader",
        description="Generate a traceable regulatory safety report from an ICSR line listing.",
    )
    parser.add_argument("--version", action="version", version=f"pader {__version__}")
    sub = parser.add_subparsers(dest="command", required=True)

    gen = sub.add_parser("generate", help="Run the full pipeline and export the report.")
    gen.add_argument("--dataset", help="Path to the ICSR CSV. Defaults to the first CSV in data/.")
    gen.add_argument("--report-type", default=DEFAULT_REPORT_TYPE,
                     help=f"Report config name. Available: {', '.join(available_report_types()) or 'none'}")
    gen.add_argument("--product", default=DEFAULT_PRODUCT,
                     help=f"Product config name. Available: {', '.join(available_products()) or 'none'}")
    gen.add_argument("--provider", default=DEFAULT_PROVIDER, choices=["groq", "offline"])
    gen.add_argument("--model", default=DEFAULT_MODEL)
    gen.add_argument("--out", default=OUTPUT_DIR, help="Output directory.")
    gen.add_argument("--formats", nargs="+", default=list(FORMATS), choices=list(FORMATS))
    gen.add_argument("--approve-all", action="store_true",
                     help="Auto-approve every section that passes grounding (unattended runs).")
    gen.add_argument("--force", action="store_true",
                     help="Export even if sections are blocked; output is marked as a draft.")
    gen.add_argument("--no-trace", action="store_true", help="Omit evidence footnotes and appendix.")
    gen.add_argument("--json", dest="json_out", help="Write the machine-readable run record here.")
    gen.add_argument("-v", "--verbose", action="store_true")

    pr = sub.add_parser("prompt", help="Print the exact context assembled for one section.")
    pr.add_argument("section", help="Section id, e.g. narrative_summary")
    pr.add_argument("--dataset")
    pr.add_argument("--report-type", default=DEFAULT_REPORT_TYPE)
    pr.add_argument("--product", default=DEFAULT_PRODUCT)

    ver = sub.add_parser("verify", help="Generate and report grounding only; write nothing.")
    ver.add_argument("--dataset")
    ver.add_argument("--report-type", default=DEFAULT_REPORT_TYPE)
    ver.add_argument("--product", default=DEFAULT_PRODUCT)
    ver.add_argument("--provider", default="offline", choices=["groq", "offline"])
    ver.add_argument("--model", default=DEFAULT_MODEL)

    ev = sub.add_parser(
        "evaluate",
        help="Run every dataset × report type and report the quality gates.",
    )
    ev.add_argument("--datasets", nargs="+", help="Dataset paths. Defaults to every CSV in data/.")
    ev.add_argument("--report-types", nargs="+", default=available_report_types())
    ev.add_argument("--product", default=DEFAULT_PRODUCT)
    ev.add_argument("--provider", default="offline", choices=["groq", "offline"])
    ev.add_argument("--json", dest="json_out", help="Write the full evaluation record here.")

    sub.add_parser("analyses", help="List every registered analysis.")
    sub.add_parser("report-types", help="List available report configurations.")
    return parser


def _pipeline(args) -> ReportPipeline:
    return ReportPipeline(
        dataset_path=resolve_dataset(getattr(args, "dataset", None)),
        report_type=args.report_type,
        product=args.product,
        provider=getattr(args, "provider", "offline"),
        model=getattr(args, "model", None),
    )


def _cmd_generate(args) -> int:
    logging.basicConfig(
        level=logging.INFO if args.verbose else logging.WARNING,
        format="%(levelname)s %(name)s: %(message)s",
    )
    green, red, yellow, dim, reset = _colour(True)

    pipeline = _pipeline(args)
    provenance = pipeline.packet.provenance

    print(f"\n{pipeline.config.full_name} ({pipeline.config.report_type})")
    print(f"{dim}dataset {os.path.basename(pipeline.dataset_path)} · "
          f"sha256:{provenance.dataset_sha256[:12]} · "
          f"{pipeline.validation.total_rows:,} rows → {pipeline.validation.unique_cases:,} cases{reset}")
    print(f"{dim}analyses computed: {', '.join(pipeline.packet.available())}{reset}\n")

    for section_config in pipeline.config.sections:
        section = pipeline.generate_section(section_config.id)
        report = section.grounding
        mark = f"{green}PASS{reset}" if section.grounded else f"{red}FAIL{reset}"
        note = f" {yellow}(fell back to {section.provider}){reset}" if section.fell_back else ""
        print(f"  {mark}  {section_config.id:<24} {report.summary() if report else ''}{note}")

        if report and not report.passed:
            for claim in report.unsupported[:4]:
                print(f"        {red}unsupported numeral{reset} {claim.numeral!r} "
                      f"— {claim.sentence[:90]}")
            for violation in report.violations[:4]:
                print(f"        {red}{violation.code}{reset} — {violation.matched_text!r} "
                      f"in: {violation.sentence[:80]}")

    verdict = pipeline.grounding_summary()
    print(f"\n{'-' * 72}")
    print(f"Grounding: {verdict['numerals_resolved']}/{verdict['numerals_total']} numerals "
          f"resolved · {verdict['violation_count']} forbidden assertion(s) · "
          f"status {green + 'PASS' + reset if verdict['passed'] else red + 'FAIL' + reset}")

    if args.approve_all:
        approved = pipeline.approve_all_grounded()
        print(f"Auto-approved {len(approved)} grounded section(s) (--approve-all).")
    else:
        print(f"{yellow}Sections await human review.{reset} Approve them in the review app "
              f"(streamlit run review/app.py), or pass --approve-all.")

    exit_code = 0
    try:
        written = export(pipeline, args.out, formats=args.formats,
                         force=args.force, trace=not args.no_trace)
        print("\nWritten:")
        for fmt, path in written.items():
            print(f"  {fmt:<5} {path}")
    except ExportBlocked as exc:
        print(f"\n{red}Export blocked.{reset} {exc}")
        exit_code = 2

    if args.json_out:
        record = {
            "provenance": provenance.as_dict(),
            "validation": pipeline.validation.as_dict(),
            "grounding": verdict,
            "sections": {
                sid: {
                    "provider": s.provider, "fell_back": s.fell_back,
                    "review": s.review.value, "grounded": s.grounded,
                }
                for sid, s in pipeline.sections.items()
            },
        }
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as handle:
            json.dump(record, handle, indent=2, default=str)
        print(f"  json  {args.json_out}")

    return exit_code


def _cmd_prompt(args) -> int:
    print(_pipeline(args).prompt_preview(args.section))
    return 0


def _cmd_verify(args) -> int:
    pipeline = _pipeline(args)
    pipeline.generate_all()
    print(json.dumps(pipeline.grounding_summary(), indent=2, default=str))
    return 0 if pipeline.grounding_summary()["passed"] else 2


def _cmd_evaluate(args) -> int:
    from pader.config.settings import DATA_DIR
    from pader.evaluation import aggregate, evaluate_run

    green, red, _yellow, dim, reset = _colour(True)

    datasets = args.datasets or [
        os.path.join(DATA_DIR, f) for f in sorted(os.listdir(DATA_DIR)) if f.endswith(".csv")
    ]
    if not datasets:
        print(f"error: no datasets found in {DATA_DIR}", file=sys.stderr)
        return 1

    runs = []
    print(f"\nEvaluating {len(datasets)} dataset(s) × {len(args.report_types)} report type(s)\n")

    for dataset in datasets:
        for report_type in args.report_types:
            pipeline = ReportPipeline(
                dataset_path=dataset, report_type=report_type,
                product=args.product, provider=args.provider,
            )
            pipeline.generate_all()
            metrics = evaluate_run(pipeline)
            runs.append(metrics)

            mark = f"{green}PASS{reset}" if metrics.passed else f"{red}FAIL{reset}"
            print(f"  {mark}  {os.path.basename(dataset):<40} {report_type:<6} "
                  f"{dim}{metrics.signals['numerals_resolved']}/"
                  f"{metrics.signals['numerals_total']} numerals · "
                  f"{metrics.signals['mean_evidence_utilisation_pct']}% evidence used{reset}")
            for gate in metrics.failures:
                print(f"        {red}{gate.name}{reset}: {gate.detail}")

    summary = aggregate(runs)
    print(f"\n{'-' * 72}")
    print(f"Pass rate: {summary['pass_rate_pct']}% ({summary['passed']}/{summary['runs']})")
    print(f"Failures by gate: {summary['failures_by_gate']}")
    print(f"Mean numeral density: {summary['mean_numeral_density']} per section · "
          f"mean evidence utilisation: {summary['mean_evidence_utilisation_pct']}% · "
          f"fallback rate: {summary['mean_fallback_rate_pct']}%")

    if args.json_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.json_out)), exist_ok=True)
        with open(args.json_out, "w", encoding="utf-8") as handle:
            json.dump({"summary": summary, "runs": [r.as_dict() for r in runs]},
                      handle, indent=2, default=str)
        print(f"\nWritten: {args.json_out}")

    return 0 if summary["pass_rate_pct"] == 100.0 else 2


def _cmd_analyses(_args) -> int:
    print("Registered analyses — report configs reference these by name:\n")
    for name, description in describe().items():
        print(f"  {name:<24} {description}")
    return 0


def _cmd_report_types(_args) -> int:
    print("Available report configurations:\n")
    for name in available_report_types():
        config = load_report_config(name)
        print(f"  {name:<10} {config.full_name}")
        print(f"  {'':<10} {len(config.sections)} sections · "
              f"analyses: {', '.join(config.required_analyses)}\n")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    args = _build_parser().parse_args(argv)
    handlers = {
        "generate": _cmd_generate,
        "prompt": _cmd_prompt,
        "verify": _cmd_verify,
        "evaluate": _cmd_evaluate,
        "analyses": _cmd_analyses,
        "report-types": _cmd_report_types,
    }
    try:
        return handlers[args.command](args)
    except (ConfigError, FileNotFoundError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":                            # pragma: no cover
    sys.exit(main())
