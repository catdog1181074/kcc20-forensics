from __future__ import annotations

import gzip
import hashlib
import json

import httpx
import pytest
from typer.testing import CliRunner

from kcc20_forensics.capture import SnapshotTarget, capture_target
from kcc20_forensics.cli import app


def test_capture_hashes_decompressed_body_and_is_immutable(tmp_path):
    body = b'{"public":"chain-data"}\n'
    transport = httpx.MockTransport(
        lambda request: httpx.Response(200, content=body, headers={"content-type": "application/json"})
    )
    target = SnapshotTarget("transaction", "kaspa_rest", "https://example.invalid/tx?resolved=true")
    record = capture_target(target, root=tmp_path, run_id="fixed", transport=transport)
    assert record["sha256"] == hashlib.sha256(body).hexdigest()
    assert record["request_parameters"] == {"resolved": ["true"]}
    with gzip.open(tmp_path / record["body_path"], "rb") as handle:
        assert handle.read() == body
    with pytest.raises(FileExistsError):
        capture_target(target, root=tmp_path, run_id="fixed", transport=transport)


def test_graph_cli_validates_example(tmp_path):
    # Resolve the repository example without embedding a workstation path.
    from pathlib import Path
    source = Path(__file__).parents[1] / "examples/bubblemaps/example_graph.json"
    output = tmp_path / "graph.json"
    result = CliRunner().invoke(app, ["graph", str(source), str(output)])
    assert result.exit_code == 0, result.output
    payload = json.loads(output.read_text())
    assert payload["schema_version"] == "1.0"


def test_public_fixture_transaction_cli(public_transaction_payload):
    from pathlib import Path
    fixture = Path(__file__).parents[1] / "fixtures/public/kaspa_tx_d83b3ac5_normalized.json"
    address = "kaspa:qzj9krswlhhx5ec5gf5mgkljppz73cu24guyg5ccgz7pngtqnagpq9yh0hu2s"
    result = CliRunner().invoke(
        app, ["transaction-file", str(fixture), "--address", address]
    )
    assert result.exit_code == 0, result.output
    payload = json.loads(result.output)
    assert payload["fee_sompi"] == 26_550_720
    assert payload["address_net_sompi"] == -9_995_137_219_546
