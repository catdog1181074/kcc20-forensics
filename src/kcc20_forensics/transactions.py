"""Canonical transaction models and exact sompi accounting.

All monetary quantities remain integers.  Conversion to KAS belongs at display
boundaries so forensic ledgers never depend on binary floating-point rounding.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping

SOMPI_PER_KAS = 100_000_000


@dataclass(frozen=True, order=True)
class Outpoint:
    transaction_id: str
    index: int

    def __post_init__(self) -> None:
        if len(self.transaction_id) != 64:
            raise ValueError("transaction ID must contain 64 hexadecimal characters")
        bytes.fromhex(self.transaction_id)
        if self.index < 0:
            raise ValueError("outpoint index must be nonnegative")

    def __str__(self) -> str:
        return f"{self.transaction_id}:{self.index}"


@dataclass(frozen=True)
class TransactionInput:
    previous_outpoint: Outpoint
    previous_amount_sompi: int
    previous_address: str | None


@dataclass(frozen=True)
class TransactionOutput:
    index: int
    amount_sompi: int
    address: str | None
    script_public_key: str | None = None


@dataclass(frozen=True)
class Transaction:
    transaction_id: str
    inputs: tuple[TransactionInput, ...]
    outputs: tuple[TransactionOutput, ...]
    accepting_block_time_ms: int | None = None
    accepting_daa_score: int | None = None

    @property
    def input_sompi(self) -> int:
        return sum(item.previous_amount_sompi for item in self.inputs)

    @property
    def output_sompi(self) -> int:
        return sum(item.amount_sompi for item in self.outputs)

    @property
    def fee_sompi(self) -> int:
        value = self.input_sompi - self.output_sompi
        if value < 0:
            raise ValueError("transaction outputs exceed resolved inputs")
        return value

    def address_net_sompi(self, address: str) -> int:
        received = sum(item.amount_sompi for item in self.outputs if item.address == address)
        spent = sum(
            item.previous_amount_sompi
            for item in self.inputs
            if item.previous_address == address
        )
        return received - spent

    @property
    def input_addresses(self) -> tuple[str, ...]:
        return tuple(sorted({item.previous_address for item in self.inputs if item.previous_address}))

    @property
    def output_addresses(self) -> tuple[str, ...]:
        return tuple(sorted({item.address for item in self.outputs if item.address}))


def _integer(row: Mapping[str, Any], *names: str, default: int | None = None) -> int:
    for name in names:
        if row.get(name) is not None:
            return int(row[name])
    if default is not None:
        return default
    raise ValueError(f"missing integer field; expected one of {names}")


def normalize_transaction(payload: Mapping[str, Any]) -> Transaction:
    """Normalize a Kaspa REST transaction with resolved previous outpoints."""
    txid = str(payload.get("transaction_id") or payload.get("transactionId") or "")
    inputs: list[TransactionInput] = []
    for row in payload.get("inputs", []):
        previous = row.get("previous_outpoint") or {}
        previous_hash = (
            row.get("previous_outpoint_hash")
            or previous.get("transaction_id")
            or previous.get("transactionId")
        )
        previous_index = (
            row.get("previous_outpoint_index")
            if row.get("previous_outpoint_index") is not None
            else previous.get("index")
        )
        if previous_hash is None or previous_index is None:
            raise ValueError("input lacks a previous outpoint")
        inputs.append(
            TransactionInput(
                previous_outpoint=Outpoint(str(previous_hash), int(previous_index)),
                previous_amount_sompi=_integer(
                    row, "previous_outpoint_amount", "previousOutpointAmount"
                ),
                previous_address=row.get("previous_outpoint_address")
                or row.get("previousOutpointAddress"),
            )
        )

    outputs = tuple(
        TransactionOutput(
            index=_integer(row, "index"),
            amount_sompi=_integer(row, "amount"),
            address=row.get("script_public_key_address") or row.get("scriptPublicKeyAddress"),
            script_public_key=row.get("script_public_key") or row.get("scriptPublicKey"),
        )
        for row in payload.get("outputs", [])
    )
    transaction = Transaction(
        transaction_id=txid,
        inputs=tuple(inputs),
        outputs=outputs,
        accepting_block_time_ms=(
            _integer(payload, "accepting_block_time", "acceptingBlockTime")
            if payload.get("accepting_block_time") is not None
            or payload.get("acceptingBlockTime") is not None
            else None
        ),
        accepting_daa_score=(
            _integer(payload, "accepting_block_daa_score", "acceptingBlockDaaScore")
            if payload.get("accepting_block_daa_score") is not None
            or payload.get("acceptingBlockDaaScore") is not None
            else None
        ),
    )
    transaction.fee_sompi
    return transaction


def deduplicate_transactions(transactions: Iterable[Transaction]) -> tuple[Transaction, ...]:
    """Reject conflicting records and return a deterministic transaction tuple."""
    by_id: dict[str, Transaction] = {}
    for transaction in transactions:
        prior = by_id.get(transaction.transaction_id)
        if prior is not None and prior != transaction:
            raise ValueError(f"conflicting records for {transaction.transaction_id}")
        by_id[transaction.transaction_id] = transaction
    return tuple(
        sorted(
            by_id.values(),
            key=lambda row: (row.accepting_block_time_ms or 0, row.transaction_id),
        )
    )


def sompi_to_kas(value: int) -> str:
    """Return an exact fixed-point KAS string without float conversion."""
    sign = "-" if value < 0 else ""
    absolute = abs(value)
    whole, fraction = divmod(absolute, SOMPI_PER_KAS)
    return f"{sign}{whole}.{fraction:08d}"

