"""Run each version pair on its own internal Docker network and database."""

import json
import math
import re
import secrets
import subprocess
import time
from dataclasses import dataclass
from urllib.parse import quote

from .manifest import Image, Manifest

HTTP_PROBE = """
import http.client, json, sys
request = json.load(sys.stdin)
client = http.client.HTTPConnection('application', request['port'], timeout=request['timeout'])
body = json.dumps(request['body']) if request['body'] is not None else None
try:
    client.request(request['method'], request['path'], body, {'Content-Type': 'application/json'})
    response = client.getresponse()
    contents = response.read(1048577)
    if len(contents) > 1048576:
        print(json.dumps({'error': 'response_too_large'}))
    else:
        try:
            value = json.loads(contents)
        except (ValueError, UnicodeError, RecursionError):
            value = None
        print(json.dumps({'status': response.status, 'body': value}))
except TimeoutError:
    print(json.dumps({'error': 'http_timeout'}))
except (OSError, http.client.HTTPException):
    print(json.dumps({'error': 'http_unavailable'}))
finally:
    client.close()
"""


class ExecutionError(RuntimeError):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code = code


def docker(*args: str, timeout: float, data: str | None = None) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["docker", *args],
            input=data,
            capture_output=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except FileNotFoundError:
        raise ExecutionError("docker_missing", "Install the Docker CLI and start its Linux engine.") from None
    except OSError:
        raise ExecutionError("docker_unavailable", "Could not execute the Docker CLI.") from None
    except subprocess.TimeoutExpired:
        raise ExecutionError("deadline", "Docker command exceeded its time budget.") from None


def preflight(manifest: Manifest, deadline: float) -> dict[str, str]:
    result = docker("version", "--format", "{{.Server.Os}}", timeout=remaining(deadline))
    if result.returncode or result.stdout.strip() != "linux":
        raise ExecutionError("engine_unavailable", "Start a Linux Docker engine and check the current Docker context.")

    resolved: dict[str, str] = {}
    for image in (manifest.database.image, manifest.http_client, manifest.rollback, manifest.candidate):
        if image.reference in resolved:
            continue
        result = docker(
            "image", "inspect", "--format", "{{.Os}}/{{.Architecture}} {{.Id}}", image.reference,
            timeout=remaining(deadline),
        )
        if result.returncode:
            raise ExecutionError("image_unavailable", f"Load or pull pinned image {image.reference} before running.")
        platform, _, image_id = result.stdout.strip().partition(" ")
        if platform != manifest.platform or not image_id.startswith("sha256:"):
            raise ExecutionError("image_platform", f"Image {image.reference} must resolve for {manifest.platform}.")
        resolved[image.reference] = image_id
    return resolved


def remaining(deadline: float) -> float:
    seconds = deadline - time.monotonic()
    if seconds <= 0:
        raise ExecutionError("deadline", "The rehearsal execution deadline expired.")
    return seconds


@dataclass(frozen=True)
class Response:
    status: int
    body: object


class DockerCase:
    def __init__(self, manifest: Manifest, run_id: str, case: str, deadline: float) -> None:
        self.manifest = manifest
        self.deadline = deadline
        self.label = f"io.revenant.run={run_id}"
        self.network = f"revenant-{run_id}-{case}"
        self.db = f"{self.network}-db"
        self.client = f"{self.network}-client"
        self.app = f"{self.network}-app"
        self.password = secrets.token_hex(24)
        self.test_key = secrets.token_hex(32)
        self.volume = f"{self.network}-data"
        self.resources: list[tuple[str, str]] = []

    def _command(self, *args: str, data: str | None = None, cap: float = 15) -> subprocess.CompletedProcess[str]:
        return docker(*args, data=data, timeout=min(cap, remaining(self.deadline)))

    def _require(self, code: str, detail: str, *args: str, data: str | None = None, cap: float = 15) -> str:
        result = self._command(*args, data=data, cap=cap)
        if result.returncode:
            raise ExecutionError(code, detail)
        return result.stdout

    def _start(
        self, name: str, alias: str, image: Image, *,
        environment: tuple[str, ...] = (), entrypoint: tuple[str, ...] = (), mount: tuple[str, ...] = (),
    ) -> None:
        self.resources.append(("container", name))
        env_flags = [argument for item in environment for argument in ("--env", item)]
        entrypoint_flag = ("--entrypoint", entrypoint[0]) if entrypoint else ()
        self._require(
            "container_start", f"Could not start {alias} using {image.reference}.",
            "run", "--detach", "--pull=never", "--name", name, "--label", self.label,
            "--network", self.network, "--network-alias", alias, "--platform", self.manifest.platform,
            "--security-opt", "no-new-privileges", *env_flags, *mount, *entrypoint_flag, image.reference,
            *entrypoint[1:],
        )

    def setup(self) -> None:
        self.resources.append(("network", self.network))
        self._require(
            "network_create", "Could not create the private rehearsal network.",
            "network", "create", "--internal", "--label", self.label, self.network,
        )
        self.resources.append(("volume", self.volume))
        self._require(
            "volume_create", "Could not create the private PostgreSQL volume.",
            "volume", "create", "--label", self.label, self.volume,
        )
        self._start(
            self.db, "database", self.manifest.database.image,
            environment=("POSTGRES_DB=rehearsal", "POSTGRES_USER=rehearsal", f"POSTGRES_PASSWORD={self.password}"),
            mount=("--mount", f"type=volume,source={self.volume},target=/var/lib/postgresql/data"),
        )
        ready_by = time.monotonic() + min(20, remaining(self.deadline))
        while self._command(
            "exec", self.db, "pg_isready", "-h", "127.0.0.1", "-U", "rehearsal", "-d", "rehearsal", cap=4,
        ).returncode:
            if time.monotonic() >= ready_by:
                raise ExecutionError("database_unready", "PostgreSQL did not become ready.")
            time.sleep(0.20)
        self._psql(self.manifest.database.bootstrap_sql, "schema_setup")
        self._start(
            self.client, "client", self.manifest.http_client,
            entrypoint=("python", "-c", "import time; time.sleep(86400)"),
        )

    def _psql(self, sql: str, code: str, ref: str | None = None) -> str:
        flags = ("-v", f"record_ref={ref}") if ref is not None else ()
        result = self._command(
            "exec", "-i", self.db, "psql", "-XqAtw", "-v", "ON_ERROR_STOP=1", "-v", "VERBOSITY=sqlstate", *flags,
            "-U", "rehearsal", "-d", "rehearsal", data=sql + "\n",
        )
        if result.returncode:
            state = re.search(r"ERROR:\s+([0-9A-Z]{5})\b", result.stderr)
            detail = f"PostgreSQL returned SQLSTATE {state[1]}." if state else "Check PostgreSQL readiness and connection."
            raise ExecutionError(code, detail)
        return result.stdout.strip()

    def start_app(self, image: Image) -> None:
        self._start(
            self.app, "application", image,
            environment=(
                "REVENANT_DB_HOST=database", "REVENANT_DB_PORT=5432", "REVENANT_DB_NAME=rehearsal",
                "REVENANT_DB_USER=rehearsal", f"REVENANT_DB_PASSWORD={self.password}",
                f"REVENANT_TEST_KEY={self.test_key}", f"REVENANT_PORT={self.manifest.port}",
            ),
        )
        ready_by = time.monotonic() + min(15, remaining(self.deadline))
        while True:
            try:
                if self.request("GET", self.manifest.health_path, timeout=1).status == 200:
                    return
            except ExecutionError as exc:
                if exc.code not in {"http_timeout", "http_unavailable"}:
                    raise
            if time.monotonic() >= ready_by:
                raise ExecutionError("application_unready", f"Image {image.reference} did not become ready.")
            time.sleep(0.15)

    def stop_app(self) -> None:
        self._require("handoff", "Could not stop the writer before starting the reader.", "stop", "-t", "2", self.app)
        self._require("handoff", "Could not remove the stopped writer.", "rm", "-v", self.app)
        self.resources.remove(("container", self.app))

    def request(
        self, method: str, path: str, body: dict | None = None, timeout: float = 5,
    ) -> Response:
        data = json.dumps(
            {"method": method, "path": path, "body": body, "port": self.manifest.port,
             "timeout": min(timeout, remaining(self.deadline))},
            allow_nan=False,
        )
        raw = self._require(
            "http_client", "The HTTP probe did not complete.", "exec", "-i", self.client, "python", "-c",
            HTTP_PROBE, data=data, cap=timeout + 6,
        )
        try:
            result = json.loads(raw)
        except ValueError:
            raise ExecutionError("http_client", "The HTTP probe returned invalid evidence.") from None
        if "error" in result:
            raise ExecutionError(result["error"], "Could not capture a complete HTTP response.")
        return Response(result["status"], result["body"])

    def read(self, ref: str) -> Response:
        return self.request("GET", self.manifest.read.path.replace("{record_ref}", quote(ref, safe="")))

    def snapshot(self, ref: str) -> dict:
        sql = f"BEGIN READ ONLY;\n{self.manifest.database.snapshot_sql.rstrip().rstrip(';')};\nROLLBACK;"
        raw = self._psql(sql, "snapshot_sql", ref)
        try:
            fields = json.loads(raw)
        except (ValueError, RecursionError):
            fields = None
        if not isinstance(fields, dict):
            raise ExecutionError("snapshot_invalid", "The snapshot query must return exactly one JSON object.")
        return {key: fields[key] for key in self.manifest.database.snapshot_fields if key in fields
                and (type(fields[key]) in (str, int, bool, type(None))
                     or (type(fields[key]) is float and math.isfinite(fields[key])))}

    def close(self) -> list[str]:
        failed = []
        for kind, name in reversed(self.resources):
            args = ("rm", "-f", "-v", name) if kind == "container" else (kind, "rm", name)
            try:
                result = docker(*args, timeout=5)
                if result.returncode and "no such" not in result.stderr.lower() and "not found" not in result.stderr.lower():
                    failed.append(name)
            except ExecutionError:
                failed.append(name)
        return failed
