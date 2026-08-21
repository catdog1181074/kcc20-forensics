"""Immutable public-response capture with decompressed-payload hashes."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import re
from typing import Any, Iterable
from urllib.parse import parse_qs, urlsplit

import httpx


@dataclass(frozen=True)
class SnapshotTarget:
    label: str
    source: str
    url: str
    notes: str = ""


def _slug(value: str) -> str:
    return re.sub(r"[^a-z0-9_.-]+", "-", value.lower()).strip("-")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _run_id(moment: datetime) -> str:
    return moment.strftime("%Y%m%dT%H%M%S.%fZ")


def capture_target(
    target: SnapshotTarget,
    *,
    root: Path,
    run_id: str,
    timeout_seconds: float = 30.0,
    transport: httpx.BaseTransport | None = None,
) -> dict[str, Any]:
    """Capture one body exclusively; the manifest hash covers raw response bytes."""
    started = _utc_now()
    status: int | None = None
    headers: dict[str, str] = {}
    body: bytes | None = None
    error: str | None = None
    try:
        with httpx.Client(
            timeout=timeout_seconds,
            transport=transport,
            headers={"User-Agent": "kcc20-forensics/0.1.0"},
            follow_redirects=True,
        ) as client:
            response = client.get(target.url)
            status = response.status_code
            headers = dict(response.headers)
            body = response.content
            response.raise_for_status()
    except httpx.HTTPError as exc:
        error = f"{type(exc).__name__}: {exc}"
    finished = _utc_now()
    record: dict[str, Any] = {
        **asdict(target),
        "method": "GET",
        "request_parameters": parse_qs(urlsplit(target.url).query, keep_blank_values=True),
        "retrieval_started_utc": started.isoformat(),
        "retrieval_finished_utc": finished.isoformat(),
        "elapsed_seconds": (finished - started).total_seconds(),
        "http_status": status,
        "content_type": headers.get("content-type"),
        "response_headers": headers,
        "error": error,
        "body_path": None,
        "sha256": None,
        "body_bytes": None,
    }
    if body is not None:
        relative = Path("evidence") / _slug(target.source) / run_id / f"{_slug(target.label)}.body.gz"
        path = root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("xb") as raw:
            with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as compressed:
                compressed.write(body)
        record.update(
            body_path=relative.as_posix(),
            sha256=hashlib.sha256(body).hexdigest(),
            body_bytes=len(body),
        )
    return record


def capture_run(
    targets: Iterable[SnapshotTarget], *, root: Path, timeout_seconds: float = 30.0
) -> Path:
    started = _utc_now()
    run_id = _run_id(started)
    records = [
        capture_target(target, root=root, run_id=run_id, timeout_seconds=timeout_seconds)
        for target in targets
    ]
    manifest = {
        "schema_version": "1.0",
        "run_id": run_id,
        "run_started_utc": started.isoformat(),
        "run_finished_utc": _utc_now().isoformat(),
        "records": records,
    }
    path = root / "manifests" / f"{run_id}.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(manifest, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return path


def read_captured_json(root: Path, record: dict[str, Any]) -> Any:
    body_path = record.get("body_path")
    if not body_path:
        raise ValueError("manifest record has no captured body")
    with gzip.open(root / body_path, "rt", encoding="utf-8") as handle:
        return json.load(handle)

