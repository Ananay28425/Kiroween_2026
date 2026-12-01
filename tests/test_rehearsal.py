import json
import os
from copy import deepcopy
from pathlib import Path

import pytest

from revenant import cli, runner
from revenant.manifest import InputError, parse_manifest
from revenant.runner import CaseResult, evaluate, verdict_for
from revenant.runtime import ExecutionError, Response
from tools.build_scenarios import django_scenarios, order_scenarios

BASE_IMAGE = {"reference": "sha256:" + "1" * 64}
CANDIDATE_IMAGE = {"reference": "sha256:" + "2" * 64}


@pytest.fixture
def order():
    base = {"version": 1, "http_client": BASE_IMAGE, "database": {"image": BASE_IMAGE}}
    images = {"original": BASE_IMAGE, "prepared": CANDIDATE_IMAGE, "activated": CANDIDATE_IMAGE}
    return deepcopy(order_scenarios(base, images)[0])


@pytest.mark.parametrize(
    ("mutate", "location"),
    [
        (lambda x: x.update(version=True), "version"),
        (lambda x: x["candidate"].update(reference="candidate:latest"), "candidate.reference"),
        (lambda x: x["write"].update(path="//outside.test/"), "write.path"),
        (lambda x: x["read"].update(assertions={}), "read.assertions"),
        (lambda x: x["read"].update(assertions={"/item~2name": True}), "read.assertions"),
        (lambda x: x["write"].update(record_ref_field="/item~"), "write.record_ref_field"),
        (lambda x: x["read"].update(path="/orders"), "read.path"),
    ],
)
def test_invalid_manifest_fails_before_engine(order, mutate, location, tmp_path, monkeypatch, capsys):
    mutate(order)
    manifest_path = tmp_path / "order.yaml"
    manifest_path.write_text(json.dumps(order))
    monkeypatch.setattr(cli, "run", lambda _: pytest.fail("invalid input reached the runner"))
    exit_code = cli.main(["run", "--manifest", str(manifest_path), "--report", str(tmp_path / "report.json")])
    assert exit_code == 2
    assert location in capsys.readouterr().err


@pytest.mark.parametrize(
    ("fields", "state", "status"),
    [
        ({}, "missing", "mismatch"),
        ({"amount_minor": None}, "scalar", "mismatch"),
        ({"amount_minor": 0}, "scalar", "mismatch"),
        ({"amount_minor": "4900"}, "scalar", "mismatch"),
        ({"amount_minor": 4900.0}, "scalar", "mismatch"),
        ({"amount_minor": {"raw": "private"}}, "unsupported", "mismatch"),
        ({"amount_minor": 4900}, "scalar", "passed"),
    ],
)
def test_read_assertion_distinguishes_types(order, fields, state, status):
    image = parse_manifest(json.dumps(order).encode()).rollback
    result = CaseResult("rollback", image, image)
    evaluate(Response(200, fields), 200, {"amount_minor": 4900}, result)
    assert result.status == status
    assert result.assertions[0].state == state
    if state != "scalar":
        assert result.assertions[0].observed is None


def test_nested_selectors_and_manifest_validation(order, tmp_path, monkeypatch, capsys):
    order["scenario"] = "inventory"
    order["write"]["record_ref_field"] = "/record/sku"
    order["read"]["assertions"] = {
        "/items/0/unit~1price": 184725,
        "/items/0/~0available": False,
        "/items/0/expiry": None,
        "/items/01/expiry": None,
        "/items/2": None,
        "/items/0": None,
    }
    path = tmp_path / "inventory.yaml"
    path.write_text(json.dumps(order), encoding="utf-8")
    monkeypatch.setattr(cli, "run", lambda _: pytest.fail("validation started a rehearsal"))
    assert cli.main(["validate", "--manifest", str(path)]) == 0
    assert "VALID inventory" in capsys.readouterr().out
    assert cli.main(["manifest-schema"]) == 0
    schema = json.loads(capsys.readouterr().out)
    assert schema["properties"]["version"]["const"] == 1
    assert "assertions" in schema["$defs"]["Read"]["properties"]

    manifest = parse_manifest(path.read_bytes())
    assert runner.select_value({"record": {"sku": "P-12"}}, manifest.write.record_ref_field) == "P-12"
    assert runner.select_value(["first"], "/0") == "first"
    assert runner.select_value({"": "empty key"}, "/") == "empty key"
    result = CaseResult("rollback", manifest.candidate, manifest.rollback)
    evaluate(Response(200, {"items": [{"unit/price": 184725, "~available": False, "expiry": None}]}),
             200, manifest.read.assertions, result)
    assertions = {item.field: (item.state, item.observed, item.passed) for item in result.assertions}
    assert assertions == {
        "/items/0/unit~1price": ("scalar", 184725, True),
        "/items/0/~0available": ("scalar", False, True),
        "/items/0/expiry": ("scalar", None, True),
        "/items/01/expiry": ("missing", None, False),
        "/items/2": ("missing", None, False),
        "/items/0": ("unsupported", None, False),
    }


def test_case_matrix_retains_mismatch_when_later_execution_fails(order, monkeypatch):
    manifest = parse_manifest(json.dumps(order).encode())
    active = {}
    storage = {}

    class Case:
        def __init__(self, scenario, run_id, case, deadline):
            self.name = case

        def setup(self):
            storage[self.name] = {}

        def start_app(self, image):
            active[self.name] = image.reference

        def request(self, method, path, body):
            assert method == "POST" and path == "/orders"
            assert not storage[self.name]
            storage[self.name].update(body)
            return Response(201, {"id": body["id"]})

        def snapshot(self, ref):
            assert ref == "R-49"
            return dict(storage[self.name])

        def stop_app(self):
            active.pop(self.name)

        def read(self, ref):
            if self.name == "rollback":
                raise ExecutionError("http_timeout", "Incomplete read")
            body = dict(storage[self.name])
            if self.name == "upgrade":
                body["amount_minor"] = 0
            return Response(200, body)

        def close(self):
            active.pop(self.name, None)
            return []

    monkeypatch.setattr(runner, "preflight", lambda *_: {})
    monkeypatch.setattr(runner, "DockerCase", Case)
    report = runner.run(manifest)
    cases = report["cases"]
    assert report["verdict"] == "inconclusive"
    assert [case["status"] for case in cases] == ["passed", "passed", "mismatch", "error"]
    assert cases[2]["stored"]["amount_minor"] == 4900
    assert cases[3]["code"] == "http_timeout"
    assert not active


def test_control_mismatch_has_priority_over_cross_version_mismatch(order):
    image = parse_manifest(json.dumps(order).encode()).rollback
    cases = [CaseResult(name, image, image, "passed") for name, _, _ in runner.PLAN]
    assert verdict_for(cases) == "passed"
    cases[3].status = "mismatch"
    assert verdict_for(cases) == "incompatible"
    cases[1].status = "mismatch"
    assert verdict_for(cases) == "inconclusive"


def test_default_report_path_is_fresh_and_replayable_after_preflight_failure(order, tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    manifest = tmp_path / "order.json"
    manifest.write_text(json.dumps(order))

    def unavailable(*_):
        raise ExecutionError("engine_unavailable", "Test engine unavailable.")

    monkeypatch.setattr(runner, "preflight", unavailable)
    for _ in range(2):
        assert cli.main(["run", "--manifest", str(manifest)]) == 2

    output_dir = tmp_path / "artifacts/runs"
    reports = [path for path in output_dir.glob("*.json") if not path.name.startswith("inputs-")]
    assert len(reports) == 2
    for path in reports:
        report = json.loads(path.read_bytes())
        assert report["run_id"] == path.stem
        assert report["verdict"] == "inconclusive"
        assert report["error"]["code"] == "engine_unavailable"
        assert cli.load_replay(path)[1] == path.stem


def test_replay_checks_the_bundle_digest_and_round_trips_json_numbers(order, tmp_path, monkeypatch):
    order["write"]["fixture"]["small_number"] = 1e-7
    manifest = parse_manifest(json.dumps(order).encode())
    report = tmp_path / "order.json"

    def unavailable(*_):
        raise ExecutionError("engine_unavailable", "Test engine unavailable.")

    monkeypatch.setattr(runner, "preflight", unavailable)
    cli.save(manifest, runner.run(manifest), report)
    restored, run_id = cli.load_replay(report)
    assert restored == manifest
    assert len(run_id) == 32
    bundle = report.with_name(json.loads(report.read_bytes())["inputs_file"])
    bundle.write_bytes(bundle.read_bytes() + b" ")
    with pytest.raises(InputError, match="differ from recorded digest"):
        cli.load_replay(report)


@pytest.mark.skipif("REVENANT_DOCKER_TESTS" not in os.environ, reason="Requires built Linux fixture images")
@pytest.mark.parametrize(
    ("scenario", "expected", "verdict"),
    [
        ("django-affected", 1, "incompatible"),
        ("django-fixed", 0, "passed"),
        ("order", 1, "incompatible"),
        ("order-prepare", 0, "passed"),
        ("order-activate", 0, "passed"),
    ],
)
def test_docker_acceptance(scenario, expected, verdict):
    artifacts = Path(os.environ["REVENANT_DOCKER_TESTS"])
    path = artifacts / "scenarios" / f"{scenario}.yaml"
    report_path = artifacts / f"{scenario}.json"
    assert cli.main(["run", "--manifest", str(path), "--report", str(report_path)]) == expected
    report = json.loads(report_path.read_bytes())
    cases = report["cases"]
    assert report["complete"] and report["verdict"] == verdict
    assert [case["status"] for case in cases] == ["passed", "passed", "passed", "mismatch" if expected else "passed"]
    if scenario == "order":
        assert cases[3]["stored"] == {"id": "R-49", "currency": "USD", "amount_minor": 4900}
        amount = next(assertion for assertion in cases[3]["assertions"] if assertion["field"] == "amount_minor")
        assert amount["observed"] == 0 and amount["expected"] == 4900
        replay_path = artifacts / "order.replay.json"
        assert cli.main(["replay", "--report", str(report_path), "--output", str(replay_path)]) == expected
        replayed = json.loads(replay_path.read_bytes())
        assert replayed["replay_of"] == report["run_id"]
        assert replayed["cases"][3]["assertions"] == cases[3]["assertions"]
    if scenario == "django-affected":
        assert cases[3]["observed_status"] == 422
    if scenario == "django-fixed":
        assert cases[3]["assertions"][0]["observed"] == "compact"


def test_django_comparison_changes_only_candidate_identity_and_scenario_label():
    base = {"version": 1, "http_client": BASE_IMAGE, "database": {"image": BASE_IMAGE}}
    affected, fixed = django_scenarios(base, {
        "3.0.14": BASE_IMAGE, "3.1": CANDIDATE_IMAGE, "3.1.1": {"reference": "sha256:" + "3" * 64},
    })
    assert {key for key in affected if affected[key] != fixed[key]} == {"scenario", "candidate"}


@pytest.mark.skipif("REVENANT_DOCKER_TESTS" not in os.environ, reason="Requires built Linux fixture images")
def test_custom_fixture_uses_its_own_values_in_a_live_run(tmp_path):
    source = Path(os.environ["REVENANT_DOCKER_TESTS"]) / "scenarios/order-activate.yaml"
    manifest = parse_manifest(source.read_bytes()).model_dump(mode="json")
    manifest["scenario"] = "custom-aud-order"
    manifest["write"].update(
        record_ref_field="/id",
        fixture={"id": "R-784", "amount_minor": 184725, "currency": "AUD"},
    )
    manifest["read"]["assertions"] = {"/id": "R-784", "/amount_minor": 184725, "/currency": "AUD"}
    path = tmp_path / "custom-order.json"
    path.write_text(json.dumps(manifest), encoding="utf-8")
    report_path = tmp_path / "custom-order-report.json"
    assert cli.main(["run", "--manifest", str(path), "--report", str(report_path)]) == 0
    report = json.loads(report_path.read_bytes())
    assert report["scenario"] == "custom-aud-order"
    assert all(case["status"] == "passed" for case in report["cases"])
    rollback = report["cases"][-1]
    assert rollback["record_ref"] == "R-784"
    assert rollback["stored"] == {"id": "R-784", "amount_minor": 184725, "currency": "AUD"}
    assert {item["field"]: item["observed"] for item in rollback["assertions"]} == manifest["read"]["assertions"]
