"""Build fixture images from this checkout and generate pinned YAML-compatible manifests."""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PYTHON_IMAGE = "python:3.10-slim-bookworm"
POSTGRES_IMAGE = "postgres:17-bookworm"

DJANGO_SCHEMA = """CREATE TABLE django_session (
    session_key varchar(40) PRIMARY KEY,
    session_data text NOT NULL,
    expire_date timestamptz NOT NULL
);
CREATE INDEX django_session_expire_date ON django_session (expire_date);
CREATE TABLE fixture_record (
    id text PRIMARY KEY,
    session_key varchar(40) NOT NULL REFERENCES django_session (session_key)
);
"""
ORDER_SCHEMA = "CREATE TABLE orders (id text PRIMARY KEY, payload jsonb NOT NULL);"


def docker(*args: str, capture: bool = False) -> str:
    result = subprocess.run(["docker", *args], text=True, check=True, capture_output=capture, timeout=300)
    return result.stdout.strip() if capture else ""


def pull(image: str, platform: str) -> str:
    docker("pull", "--platform", platform, image)
    return docker("image", "inspect", "--format", "{{index .RepoDigests 0}}", image, capture=True)


def build(fixture: str, argument: str, release: str, base: str, platform: str) -> dict[str, str]:
    context = ROOT / "fixtures" / fixture
    source = hashlib.sha256()
    for data in (platform.encode(), base.encode(), release.encode(), *(p.read_bytes() for p in (
        context / "Dockerfile", context / "app.py",
    ))):
        source.update(len(data).to_bytes(8, "big"))
        source.update(data)
    revision = f"source-{source.hexdigest()}"
    name = f"revenant-{fixture}:{release}-{source.hexdigest()[:12]}"
    docker(
        "build", "--platform", platform, "--label", f"org.opencontainers.image.revision={revision}",
        "--build-arg", f"PYTHON_IMAGE={base}", "--build-arg", f"{argument}={release}", "-t", name, str(context),
    )
    reference = docker("image", "inspect", "--format", "{{.Id}}", name, capture=True)
    return {"reference": reference, "revision": revision}


def django_scenarios(base: dict, images: dict) -> list[dict]:
    database = {
        **base["database"], "schema_id": "django-session-v1", "bootstrap_sql": DJANGO_SCHEMA,
        "snapshot_sql": "SELECT json_build_object('id', id) FROM fixture_record WHERE id = :'record_ref'",
        "snapshot_fields": ["id"],
    }
    return [
        {
            **base, "database": database, "scenario": f"django-{label}", "rollback": images["3.0.14"],
            "candidate": images[version],
            "write": {"path": "/records", "status": 201, "record_ref_field": "id",
                      "fixture": {"id": "record-1", "display": "compact"}},
            "read": {"path": "/records/{record_ref}", "status": 200, "assertions": {"display": "compact"}},
        }
        for label, version in (("affected", "3.1"), ("fixed", "3.1.1"))
    ]


def order_scenarios(base: dict, images: dict) -> list[dict]:
    database = {
        **base["database"], "schema_id": "orders-v1", "bootstrap_sql": ORDER_SCHEMA,
        "snapshot_sql": "SELECT jsonb_build_object('id', id) || payload FROM orders WHERE id = :'record_ref'",
        "snapshot_fields": ["id", "currency", "total_cents", "amount_minor"],
    }
    fixture = {"id": "R-49", "amount_minor": 4900, "currency": "USD"}
    return [
        {
            **base, "database": database, "scenario": name, "rollback": images[old], "candidate": images[new],
            "write": {"path": "/orders", "status": 201, "record_ref_field": "id", "fixture": fixture},
            "read": {"path": "/orders/{record_ref}", "status": 200, "assertions": fixture},
        }
        for name, old, new in (
            ("order", "original", "activated"),
            ("order-prepare", "original", "prepared"),
            ("order-activate", "prepared", "activated"),
        )
    ]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("suite", choices=["django", "order", "all"])
    parser.add_argument("--output", type=Path, default=ROOT / "artifacts" / "scenarios")
    parser.add_argument("--platform", choices=["linux/amd64", "linux/arm64"], default="linux/amd64")
    parser.add_argument("--archive", type=Path, help="Save the exact application images for replay.")
    args = parser.parse_args()
    python = pull(PYTHON_IMAGE, args.platform)
    postgres = pull(POSTGRES_IMAGE, args.platform)
    base = {"version": 1, "platform": args.platform, "http_client": {"reference": python},
            "database": {"image": {"reference": postgres}}}
    manifests = []
    if args.suite in {"all", "django"}:
        images = {version: build("django", "DJANGO_VERSION", version, python, args.platform)
                  for version in ("3.0.14", "3.1", "3.1.1")}
        manifests.extend(django_scenarios(base, images))
    if args.suite in {"all", "order"}:
        images = {release: build("order", "ORDER_RELEASE", release, python, args.platform)
                  for release in ("original", "prepared", "activated")}
        manifests.extend(order_scenarios(base, images))
    args.output.mkdir(parents=True, exist_ok=True)
    for manifest in manifests:
        path = args.output / f"{manifest['scenario']}.yaml"
        path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        print(path, flush=True)

    if args.archive:
        args.archive.parent.mkdir(parents=True, exist_ok=True)
        references = sorted({manifest[role]["reference"] for manifest in manifests for role in ("rollback", "candidate")})
        docker("image", "save", "--output", str(args.archive.resolve()), *references)


if __name__ == "__main__":
    main()
