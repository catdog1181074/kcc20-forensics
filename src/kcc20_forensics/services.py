"""Custodial/service boundaries and explicit tracing stop rules."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum
from typing import Iterable


class ServiceKind(StrEnum):
    CENTRALIZED_EXCHANGE = "centralized_exchange"
    EXCHANGE_CONSOLIDATOR = "exchange_consolidator"
    SWAP_SERVICE = "swap_service"
    BRIDGE = "bridge"
    CUSTODIAN = "custodian"
    PROTOCOL = "protocol"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class ServiceBoundary:
    address: str
    service_name: str
    kind: ServiceKind
    source: str
    confidence: str = "public_label"


class ServiceRegistry:
    def __init__(self, rows: Iterable[ServiceBoundary] = ()) -> None:
        self._rows = {row.address: row for row in rows}

    def get(self, address: str) -> ServiceBoundary | None:
        return self._rows.get(address)

    def is_boundary(self, address: str) -> bool:
        row = self.get(address)
        return row is not None and row.kind is not ServiceKind.PROTOCOL

    def require_stop(self, address: str) -> bool:
        """Return true when public tracing cannot map deposits to withdrawals."""
        return self.is_boundary(address)

    def rows(self) -> tuple[ServiceBoundary, ...]:
        return tuple(sorted(self._rows.values(), key=lambda row: row.address))

