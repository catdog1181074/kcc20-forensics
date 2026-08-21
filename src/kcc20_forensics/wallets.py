"""Deterministic wallet ledgers and signed-flow trade resolution."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal

from .transactions import Transaction, deduplicate_transactions


@dataclass(frozen=True)
class BalancePoint:
    transaction_id: str
    timestamp_ms: int | None
    delta_sompi: int
    balance_sompi: int


@dataclass(frozen=True)
class TradeWalletResolution:
    address: str | None
    status: str
    candidate_addresses: tuple[str, ...]
    limitation: str = "Resolves a signed transaction participant, not a person or ultimate controller."


def running_kas_balance(
    transactions: Iterable[Transaction], address: str, *, opening_sompi: int = 0
) -> tuple[BalancePoint, ...]:
    balance = opening_sompi
    result = []
    for transaction in deduplicate_transactions(transactions):
        delta = transaction.address_net_sompi(address)
        balance += delta
        result.append(
            BalancePoint(
                transaction.transaction_id,
                transaction.accepting_block_time_ms,
                delta,
                balance,
            )
        )
    return tuple(result)


def address_flows_sompi(transaction: Transaction) -> dict[str, int]:
    addresses = set(transaction.input_addresses) | set(transaction.output_addresses)
    return {address: transaction.address_net_sompi(address) for address in sorted(addresses)}


def resolve_signed_trade_wallet(
    transaction: Transaction,
    side: Literal["buy", "sell"],
    *,
    address_prefix: str = "kaspa:q",
) -> TradeWalletResolution:
    expected_sign = -1 if side == "buy" else 1
    candidates = tuple(
        sorted(
            address
            for address in set(transaction.input_addresses) & set(transaction.output_addresses)
            if address.startswith(address_prefix)
            and expected_sign * transaction.address_net_sompi(address) > 0
        )
    )
    if len(candidates) == 1:
        return TradeWalletResolution(candidates[0], "resolved_unique_signed_trade_flow", candidates)
    if not candidates:
        return TradeWalletResolution(None, "unresolved_no_signed_trade_flow", ())
    return TradeWalletResolution(None, "unresolved_multiple_signed_trade_flows", candidates)

