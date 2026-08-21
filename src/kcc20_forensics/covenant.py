"""Linked covenant-state decoding and transition classification."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping


def _little_opdata(value: str) -> int:
    prefix = "OpData 0x"
    if not value.startswith(prefix):
        raise ValueError("expected OpData push")
    return int.from_bytes(bytes.fromhex(value[len(prefix) :]), "little")


@dataclass(frozen=True)
class PoolState:
    outpoint: str
    creating_transaction_id: str
    output_index: int
    spent_transaction_id: str | None
    created_daa: int
    kas_reserve_sompi: int
    token_reserve: int | None


def decode_pool_state(payload: Mapping[str, Any]) -> PoolState:
    outpoint = str(payload["outpoint"])
    txid, separator, index = outpoint.partition(":")
    if not separator or len(txid) != 64:
        raise ValueError("invalid state outpoint")
    asm = payload.get("revealed_asm") or []
    if len(asm) >= 3:
        kas_reserve = _little_opdata(str(asm[1])) * 1_000_000
        token_reserve = _little_opdata(str(asm[2]))
        if kas_reserve != int(payload["value"]):
            raise ValueError("encoded KAS reserve disagrees with outpoint value")
    else:
        if payload.get("spent_txid") is not None:
            raise ValueError("spent state lacks revealed reserve data")
        kas_reserve = int(payload["value"])
        token_reserve = None
    return PoolState(
        outpoint,
        txid,
        int(index),
        payload.get("spent_txid"),
        int(payload["created_daa"]),
        kas_reserve,
        token_reserve,
    )


def order_state_chain(states: Iterable[PoolState]) -> tuple[PoolState, ...]:
    rows = tuple(states)
    if not rows:
        raise ValueError("empty state archive")
    by_creator = {row.creating_transaction_id: row for row in rows}
    if len(by_creator) != len(rows):
        raise ValueError("multiple states share one creating transaction")
    incoming = {row.spent_transaction_id for row in rows if row.spent_transaction_id}
    roots = [row for row in rows if row.creating_transaction_id not in incoming]
    if len(roots) != 1:
        raise ValueError(f"expected one state-chain root, found {len(roots)}")
    ordered: list[PoolState] = []
    current = roots[0]
    while True:
        if current in ordered:
            raise ValueError("cycle in state archive")
        ordered.append(current)
        if current.spent_transaction_id is None:
            break
        if current.spent_transaction_id not in by_creator:
            raise ValueError(f"missing state created by {current.spent_transaction_id}")
        current = by_creator[current.spent_transaction_id]
    if len(ordered) != len(rows):
        raise ValueError("disconnected or forked state archive")
    return tuple(ordered)


def transition_type(before: PoolState, after: PoolState) -> str:
    if before.token_reserve is None or after.token_reserve is None:
        return "unresolved"
    token_delta = after.token_reserve - before.token_reserve
    kas_delta = after.kas_reserve_sompi - before.kas_reserve_sompi
    if token_delta < 0 and kas_delta > 0:
        return "buy"
    if token_delta > 0 and kas_delta < 0:
        return "sell"
    return "non_trade"

