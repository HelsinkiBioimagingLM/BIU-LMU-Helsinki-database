from __future__ import annotations

import argparse
import sys
from pathlib import Path

from scripts.objective_pool import ObjectivePoolError, load_objective_pool

from scripts.validation.events import validate_event_ledgers
from scripts.validation.instrument import validate_instrument_ledgers
from scripts.validation.model import ValidationIssue
from scripts.site_root import add_root_argument, enter_site_root


def print_validation_report(issues: list[ValidationIssue], *, report_name: str = "failures") -> None:
    if not issues:
        return

    print(f"\nValidation {report_name} detected:", file=sys.stderr)
    for index, issue in enumerate(issues, start=1):
        print(f"  {index}. [{issue.code}] {issue.path}", file=sys.stderr)
        print(f"     {issue.message}", file=sys.stderr)
    print(f"\nTotal validation {report_name}: {len(issues)}", file=sys.stderr)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate instrument, QC and maintenance ledgers.")
    add_root_argument(parser)
    # argv=None means "called from Python": do not read the host process's argv.
    args = parser.parse_args(argv if argv is not None else [])
    enter_site_root(args.root)

    instrument_ids, issues, warnings = validate_instrument_ledgers()
    event_report = validate_event_ledgers(instrument_ids=instrument_ids)
    issues.extend(event_report.errors)
    warnings.extend(event_report.warnings)

    # Instrument-only fixtures may omit this extension entirely.
    # Once either half exists, require both.
    root = Path.cwd()
    if (root / "schema/objective_pool.schema.json").exists() or (root / "inventory/objective_pool.yaml").exists():
        try:
            load_objective_pool(root)
        except ObjectivePoolError as error:
            issues.append(ValidationIssue("objective_pool", "inventory/objective_pool.yaml", str(error)))

    if warnings:
        print_validation_report(warnings, report_name="warnings")

    if event_report.migration_notices:
        print_validation_report(event_report.migration_notices, report_name='migration notices')

    if issues:
        print_validation_report(issues)
        return 1

    print("Validation passed.")
    return 0
