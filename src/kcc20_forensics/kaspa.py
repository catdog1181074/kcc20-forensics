"""Minimal synchronous clients for public Kaspa transaction endpoints."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import httpx

from .transactions import Transaction, normalize_transaction


@dataclass
class KaspaClient:
    base_url: str = "https://api.kaspa.org"
    timeout_seconds: float = 30.0

    def _client(self) -> httpx.Client:
        return httpx.Client(
            base_url=self.base_url,
            timeout=self.timeout_seconds,
            headers={"User-Agent": "kcc20-forensics/0.1.0"},
            follow_redirects=True,
        )

    def transaction(self, transaction_id: str) -> Transaction:
        with self._client() as client:
            response = client.get(
                f"/transactions/{transaction_id}",
                params={"resolve_previous_outpoints": "light"},
            )
            response.raise_for_status()
            return normalize_transaction(response.json())

    def address_history(self, address: str, *, limit: int = 500, offset: int = 0) -> list[dict[str, Any]]:
        with self._client() as client:
            response = client.get(
                f"/addresses/{address}/full-transactions",
                params={
                    "limit": limit,
                    "offset": offset,
                    "resolve_previous_outpoints": "light",
                },
            )
            response.raise_for_status()
            payload = response.json()
        return list(payload if isinstance(payload, list) else payload.get("transactions", []))

