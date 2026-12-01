"""The four-case protocol and compatibility verdict."""

import math
import re
import time
from dataclasses import asdict, dataclass, field, fields
from datetime import datetime, timezone
from typing import Literal
from uuid import uuid4

from .manifest import Image, Manifest, Scalar
from .runtime import DockerCase, ExecutionError, Response, preflight

Verdict = Literal["passed", "incompatible", "inconclusive"]
CaseStatus = Literal["passed", "mismatch", "error", "not_run"]
EXIT_CODES = {"passed": 0, "incompatible": 1, "inconclusive": 2}
PLAN = (
    ("baseline_control", "rollback", "rollback"),
    ("candidate_control", "candidate", "candidate"),
    ("upgrade", "rollback", "candidate"),
    ("rollback", "candidate", "rollback"),
)
MISSING = object()
ARRAY_INDEX = re.compile(r"0|[1-9][0-9]*")


@dataclass
class AssertionResult:
    field: str
    expected: Scalar
    state: Literal["missing", "scalar", "unsupported"]
    observed: Scalar
    passed: bool


@dataclass
class CaseResult:
    name: str
    writer: Image
    reader: Image
    status: CaseStatus = "not_run"
    phase: str = "setup"
    code: str | None = None
    detail: str | None = None
    record_ref: str | None = None
    stored: dict[str, Scalar] | None = None
    expected_status: int | None = None
    observed_status: int | None = None
    assertions: list[AssertionResult] = field(default_factory=list)
    durations_ms: dict[str, int] = field(default_factory=dict)
    cleanup_failed: list[str] = field(default_factory=list)

    def report(self) -> dict:
        return {
            **{item.name: getattr(self, item.name) for item in fields(self)
               if item.name not in {"writer", "reader", "assertions"}},
            "writer": self.writer.model_dump(),
            "reader": self.reader.model_dump(),
            "assertions": [asdict(assertion) for assertion in self.assertions],
        }


def safe_scalar(value: object) -> bool:
    return type(value) in (str, int, bool, type(None)) or (type(value) is float and math.isfinite(value))


def select_value(body: object, selector: str) -> object:
    if not selector.startswith("/"):
        return body.get(selector, MISSING) if isinstance(body, dict) else MISSING
    for part in selector[1:].split("/"):
        key = part.replace("~1", "/").replace("~0", "~")
        if isinstance(body, dict) and key in body:
            body = body[key]
        elif isinstance(body, list) and ARRAY_INDEX.fullmatch(key) and int(key) < len(body):
            body = body[int(key)]
        else:
            return MISSING
    return body


def evaluate(response: Response, expected_status: int, oracle: dict[str, Scalar], case: CaseResult) -> None:
    case.expected_status = expected_status
    case.observed_status = response.status
    for name, expected in sorted(oracle.items()):
        value = select_value(response.body, name)
        if value is MISSING:
            result = AssertionResult(name, expected, "missing", None, False)
        elif safe_scalar(value):
            result = AssertionResult(name, expected, "scalar", value, type(value) is type(expected) and value == expected)
        else:
            result = AssertionResult(name, expected, "unsupported", None, False)
        case.assertions.append(result)
    if response.status != expected_status:
        case.status, case.code = "mismatch", "read_status"
    elif any(not assertion.passed for assertion in case.assertions):
        case.status, case.code = "mismatch", "assertion_failed"
    else:
        case.status = "passed"


def execute_case(manifest: Manifest, run_id: str, result: CaseResult, deadline: float) -> None:
    runtime = DockerCase(manifest, run_id, result.name, deadline)
    started = time.monotonic()

    def begin(phase: str) -> None:
        nonlocal started
        result.durations_ms[result.phase] = round((time.monotonic() - started) * 1000)
        started = time.monotonic()
        result.phase = phase

    try:
        runtime.setup()
        begin("writer_ready")
        runtime.start_app(result.writer)
        begin("write")
        response = runtime.request("POST", manifest.write.path, manifest.write.fixture)
        if response.status != manifest.write.status:
            raise ExecutionError("write_status", f"Expected write HTTP {manifest.write.status}, observed {response.status}.")
        reference = select_value(response.body, manifest.write.record_ref_field)
        if not isinstance(reference, str) or not reference or len(reference) > 256 or not reference.isprintable():
            raise ExecutionError("record_reference", "Writer did not return a usable record reference.")
        result.record_ref = reference
        begin("snapshot")
        result.stored = runtime.snapshot(reference)
        begin("handoff")
        runtime.stop_app()
        runtime.start_app(result.reader)
        begin("read")
        evaluate(runtime.read(reference), manifest.read.status, manifest.read.assertions, result)
    except ExecutionError as error:
        result.status, result.code, result.detail = "error", error.code, str(error)
    except KeyboardInterrupt:
        result.status, result.code = "error", "cancelled"
        raise
    finally:
        result.durations_ms[result.phase] = round((time.monotonic() - started) * 1000)
        started = time.monotonic()
        result.cleanup_failed = runtime.close()
        result.durations_ms["cleanup"] = round((time.monotonic() - started) * 1000)


def verdict_for(cases: list[CaseResult]) -> Verdict:
    by_name = {case.name: case for case in cases}
    if set(by_name) != {name for name, _, _ in PLAN} or len(cases) != len(PLAN):
        return "inconclusive"
    if any(case.status in {"error", "not_run"} or case.cleanup_failed for case in cases):
        return "inconclusive"
    if any(by_name[name].status != "passed" for name in ("baseline_control", "candidate_control")):
        return "inconclusive"
    return "incompatible" if any(case.status == "mismatch" for case in cases) else "passed"


def run(manifest: Manifest) -> dict:
    run_id = uuid4().hex
    start = time.monotonic()
    started_at = datetime.now(timezone.utc).isoformat()
    cases = [CaseResult(name, getattr(manifest, writer), getattr(manifest, reader)) for name, writer, reader in PLAN]
    deadline = start + manifest.timeout_seconds
    error = None
    resolved = {}
    try:
        resolved = preflight(manifest, deadline)
        for case in cases:
            execute_case(manifest, run_id, case, deadline)
    except ExecutionError as exc:
        error = {"code": exc.code, "detail": str(exc)}
    except KeyboardInterrupt:
        error = {"code": "cancelled", "detail": "Rehearsal interrupted."}
    return {
        "run_id": run_id,
        "scenario": manifest.scenario,
        "verdict": "inconclusive" if error else verdict_for(cases),
        "started_at": started_at,
        "finished_at": datetime.now(timezone.utc).isoformat(),
        "duration_ms": round((time.monotonic() - start) * 1000),
        "error": error,
        "complete": error is None and all(
            case.status in {"passed", "mismatch"} and not case.cleanup_failed for case in cases
        ),
        "resolved_images": resolved,
        "cases": [case.report() for case in cases],
    }
