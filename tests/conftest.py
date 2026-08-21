from __future__ import annotations

import json
from pathlib import Path

import pytest


@pytest.fixture
def public_transaction_payload():
    path = Path(__file__).parents[1] / "fixtures/public/kaspa_tx_d83b3ac5_normalized.json"
    return json.loads(path.read_text(encoding="utf-8"))

