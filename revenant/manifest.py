"""The versioned, portable scenario contract."""

import hashlib
import json
import re
from pathlib import Path
from typing import Annotated, Literal

import yaml
from pydantic import BaseModel, ConfigDict, Field, JsonValue, ValidationError, field_validator, model_validator

Scalar = str | int | float | bool | None
Name = Annotated[str, Field(pattern=r"^[a-zA-Z_][a-zA-Z0-9_]{0,63}$")]
Selector = Annotated[str, Field(
    max_length=512,
    pattern=r"^(?:[a-zA-Z_][a-zA-Z0-9_]{0,63}|(?:/(?:[^~/\x00-\x1f\x7f]|~[01])*)+)$",
)]
Status = Annotated[int, Field(ge=100, le=599)]
IMAGE_PATTERN = re.compile(r"(?:[a-z0-9][a-z0-9./:_-]*@)?sha256:[0-9a-f]{64}", re.ASCII)
MAX_MANIFEST_BYTES = 128 * 1024


class InputError(ValueError):
    """A manifest or replay bundle is invalid."""


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, allow_inf_nan=False)


class Image(StrictModel):
    reference: str
    revision: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.+-]{1,120}$")] | None = None

    @field_validator("reference")
    @classmethod
    def immutable(cls, value: str) -> str:
        if not IMAGE_PATTERN.fullmatch(value):
            raise ValueError("use an immutable image ID or repository@sha256 digest")
        return value


def validate_path(value: str) -> str:
    if (
        not value.startswith("/")
        or value.startswith("//")
        or not value.isascii()
        or any(c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value)
        or "#" in value
        or "\\" in value
    ):
        raise ValueError("use an ASCII service-relative HTTP path without a fragment")
    return value


class Operation(StrictModel):
    path: Annotated[str, Field(max_length=1024)]
    status: Status

    _path = field_validator("path")(validate_path)


class Write(Operation):
    fixture: dict[str, JsonValue]
    record_ref_field: Selector


class Read(Operation):
    assertions: Annotated[dict[Selector, Scalar], Field(min_length=1, max_length=32)]

    @field_validator("path")
    @classmethod
    def record_binding(cls, value: str) -> str:
        if value.count("{record_ref}") != 1 or any(c in value.replace("{record_ref}", "") for c in "{}"):
            raise ValueError("include exactly one {record_ref} binding")
        return value


class Database(StrictModel):
    image: Image
    schema_id: Annotated[str, Field(pattern=r"^[a-zA-Z0-9_.-]{1,80}$")]
    bootstrap_sql: Annotated[str, Field(min_length=1, max_length=32768)]
    snapshot_sql: Annotated[str, Field(min_length=1, max_length=4096)]
    snapshot_fields: Annotated[list[Name], Field(min_length=1, max_length=32)]

    @model_validator(mode="after")
    def validate_snapshot(self) -> "Database":
        if not self.snapshot_sql.lstrip().upper().startswith("SELECT "):
            raise ValueError("snapshot_sql must be a SELECT returning one JSON object")
        if ":'record_ref'" not in self.snapshot_sql or len(set(self.snapshot_fields)) != len(self.snapshot_fields):
            raise ValueError("snapshot requires :'record_ref' and unique output fields")
        return self


class Manifest(StrictModel):
    version: Literal[1]
    scenario: Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9_-]{0,79}$")]
    platform: Literal["linux/amd64", "linux/arm64"] = "linux/amd64"
    rollback: Image
    candidate: Image
    http_client: Image
    database: Database
    port: Annotated[int, Field(ge=1, le=65535)] = 8000
    health_path: Annotated[str, Field(max_length=1024)] = "/health"
    timeout_seconds: Annotated[int, Field(ge=5, le=180)] = 180
    write: Write
    read: Read

    _health_path = field_validator("health_path")(validate_path)

    @field_validator("version", mode="before")
    @classmethod
    def version_is_integer(cls, value: object) -> object:
        if type(value) is not int:
            raise ValueError("version must be an integer")
        return value


def parse_manifest(raw: bytes) -> Manifest:
    if len(raw) > MAX_MANIFEST_BYTES:
        raise InputError("manifest exceeds 128 KiB")
    try:
        try:
            data = json.loads(raw)
        except json.JSONDecodeError:
            data = yaml.safe_load(raw)
        manifest = Manifest.model_validate(data)
        if len(json_bytes(manifest.model_dump(mode="json"))) > MAX_MANIFEST_BYTES:
            raise InputError("normalized replay inputs exceed 128 KiB")
        return manifest
    except ValidationError as exc:
        details = (
            f"{'.'.join(map(str, err['loc'])) or 'manifest'}: {err['msg']}"
            for err in exc.errors(include_input=False, include_context=False, include_url=False)
        )
        raise InputError(" | ".join(details)) from None
    except InputError:
        raise
    except (yaml.YAMLError, RecursionError, UnicodeError, ValueError):
        raise InputError("manifest is not valid YAML or JSON") from None


def read_manifest(path: Path) -> Manifest:
    with path.open("rb") as source:
        return parse_manifest(source.read(MAX_MANIFEST_BYTES + 1))


def json_bytes(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, ensure_ascii=True, allow_nan=False).encode("utf-8")


def digest(value: bytes) -> str:
    return f"sha256:{hashlib.sha256(value).hexdigest()}"
