"""Render a GitHub job summary from the completed Revenant reports."""

import argparse
import json
import os
from pathlib import Path

REFERENCE_RUNS = (
    "order", "order-prepare", "order-activate", "order.replay", "django-affected", "django-fixed",
)
CASE_STATES = {"passed", "mismatch", "error", "not_run"}
VERDICTS = {"passed", "incompatible", "inconclusive"}
MISSING_CASES = ("-", "-", "-", "-")


def statuses(path: Path) -> tuple[str, ...]:
    try:
        report = json.loads(path.read_bytes())
        verdict = report["verdict"]
        cases = {case["name"]: case["status"] for case in report["cases"]}
        values = tuple(cases[name] for name in ("baseline_control", "candidate_control", "upgrade", "rollback"))
        if verdict in VERDICTS and all(value in CASE_STATES for value in values):
            return (verdict.capitalize(), *values)
    except FileNotFoundError:
        return ("Report missing", *MISSING_CASES)
    except (OSError, ValueError, TypeError, KeyError):
        pass
    return ("Invalid report", *MISSING_CASES)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifacts", type=Path)
    parser.add_argument("scenario", choices=("acceptance", *(name for name in REFERENCE_RUNS if "." not in name)))
    args = parser.parse_args()
    print("## Revenant rehearsal")
    commit = os.environ.get("GITHUB_SHA")
    if commit:
        print(f"\nTested checkout: `{commit}`.")
    if args.scenario == "acceptance":
        print("\nThe acceptance suite expects the original order and affected Django fixtures to expose incompatibilities.")
    print("\n| Scenario | Verdict | Baseline control | Candidate control | Upgrade | Rollback |")
    print("| --- | --- | --- | --- | --- | --- |")
    for name in REFERENCE_RUNS if args.scenario == "acceptance" else (args.scenario,):
        print(f"| {name} | " + " | ".join(statuses(args.artifacts / f"{name}.json")) + " |")


if __name__ == "__main__":
    main()
