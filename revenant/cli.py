"""Validate, run or replay a local rollback rehearsal."""

import argparse
import json
import os
import shlex
import signal
import sys
import tempfile
from pathlib import Path

from . import __version__
from .manifest import MAX_MANIFEST_BYTES, InputError, Manifest, digest, json_bytes, parse_manifest, read_manifest
from .runner import EXIT_CODES, run


def atomic_write(path: Path, contents: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as target:
        temporary = Path(target.name)
        try:
            target.write(contents)
        except BaseException:
            target.close()
            temporary.unlink(missing_ok=True)
            raise
    try:
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


def bundle_path(report: Path, bundle_digest: str) -> Path:
    return report.with_name(f"inputs-{bundle_digest.removeprefix('sha256:')}.json")


def save(
    manifest: Manifest, result: dict, path: Path, *, replay_of: str | None = None,
) -> None:
    bundle = json_bytes(manifest.model_dump(mode="json"))
    identity = digest(bundle)
    inputs = bundle_path(path, identity)
    if path.resolve() == inputs.resolve():
        raise InputError("report path collides with its replay bundle")
    atomic_write(inputs, bundle)
    command = f"revenant replay --report {shlex.quote(path.name)}"
    if os.name == "nt" and " " in path.name:
        command = f'revenant replay --report "{path.name}"'
    result.update(
        report_version=1,
        runner_version=__version__,
        platform=manifest.platform,
        schema_id=manifest.database.schema_id,
        database_image=manifest.database.image.model_dump(),
        fixture_digest=digest(json_bytes(manifest.write.fixture)),
        bootstrap_digest=digest(manifest.database.bootstrap_sql.encode()),
        manifest_digest=identity,
        inputs_file=inputs.name,
        replay_command=command,
        replay_of=replay_of,
    )
    atomic_write(path, (json.dumps(result, indent=2, allow_nan=False) + "\n").encode("utf-8"))


def load_replay(path: Path) -> tuple[Manifest, str]:
    try:
        report = json.loads(path.read_bytes())
    except (ValueError, RecursionError) as exc:
        raise InputError("report is not valid JSON") from exc
    if not isinstance(report, dict) or report.get("report_version") != 1 or report.get("runner_version") != __version__:
        raise InputError(f"replay requires a version-1 report made with Revenant {__version__}")
    identity = report.get("manifest_digest")
    if not isinstance(identity, str) or not identity.startswith("sha256:") or len(identity) != 71:
        raise InputError("report has no valid manifest digest")
    if any(c not in "0123456789abcdef" for c in identity[7:]):
        raise InputError("report has no valid manifest digest")
    inputs = bundle_path(path, identity)
    try:
        with inputs.open("rb") as source:
            raw = source.read(MAX_MANIFEST_BYTES + 1)
    except FileNotFoundError:
        raise InputError(f"missing replay inputs {identity}. Restore {inputs.name} beside the report.") from None
    if digest(raw) != identity:
        raise InputError(f"replay inputs differ from recorded digest {identity}")
    run_id = report.get("run_id")
    if not isinstance(run_id, str) or len(run_id) != 32 or any(c not in "0123456789abcdef" for c in run_id):
        raise InputError("report has no valid run ID")
    return parse_manifest(raw), run_id


def print_result(result: dict, path: Path) -> None:
    print(f"{result['verdict'].upper()} {result['scenario']} ({result['run_id']})")
    if result["error"]:
        print(f"  {result['error']['code']}: {result['error']['detail']}")
    for case in result["cases"]:
        detail = " / ".join(item for item in (case["code"], case["detail"]) if item)
        print(f"  {case['name']}: {case['status']}" + (f" ({detail})" if detail else ""))
        if case["status"] == "mismatch":
            if case["expected_status"] != case["observed_status"]:
                print(f"    HTTP expected {case['expected_status']}, observed {case['observed_status']}")
            for assertion in case["assertions"]:
                if not assertion["passed"]:
                    observed = repr(assertion["observed"]) if assertion["state"] == "scalar" else assertion["state"]
                    print(f"    {assertion['field']}: expected {assertion['expected']!r}, observed {observed}")
        if case["cleanup_failed"]:
            print(f"    Could not clean up: {', '.join(case['cleanup_failed'])}")
    print(f"Report: {path}")


def _interrupt(*_: object) -> None:
    raise KeyboardInterrupt


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="revenant", description=__doc__)
    commands = parser.add_subparsers(dest="verb", required=True)
    validate = commands.add_parser("validate", help="validate a manifest without Docker")
    validate.add_argument("--manifest", type=Path, required=True)
    commands.add_parser("manifest-schema", help="print the version-1 manifest JSON Schema")
    start = commands.add_parser("run", help="rehearse a manifest")
    start.add_argument("--manifest", type=Path, required=True)
    start.add_argument("--report", type=Path, help="output file (default: artifacts/runs/<run ID>.json)")
    replay = commands.add_parser("replay", help="repeat a report with its recorded inputs")
    replay.add_argument("--report", type=Path, required=True)
    replay.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.verb == "manifest-schema":
            print(json.dumps(Manifest.model_json_schema(), indent=2))
            return 0
        if args.verb == "validate":
            manifest = read_manifest(args.manifest)
            print(f"VALID {manifest.scenario} (manifest version {manifest.version})")
            return 0
        if args.verb == "run":
            manifest = read_manifest(args.manifest)
            output = args.report
            if output is not None and output.resolve() == args.manifest.resolve():
                raise InputError("report path must differ from the input manifest")
            replay_of = None
        else:
            manifest, replay_of = load_replay(args.report)
            output = args.output or args.report.with_name(f"{args.report.stem}.replay.json")
            if output.resolve() == args.report.resolve():
                raise InputError("replay output must differ from the original report")
        previous_handler = signal.signal(signal.SIGTERM, _interrupt)
        try:
            result = run(manifest)
        finally:
            signal.signal(signal.SIGTERM, previous_handler)
        if output is None:
            output = Path("artifacts/runs") / f"{result['run_id']}.json"
        save(manifest, result, output, replay_of=replay_of)
        print_result(result, output)
        return EXIT_CODES[result["verdict"]]
    except (InputError, OSError) as error:
        print(f"INCONCLUSIVE: {error}", file=sys.stderr)
        return 2
    except KeyboardInterrupt:
        print("INCONCLUSIVE: Rehearsal interrupted.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
