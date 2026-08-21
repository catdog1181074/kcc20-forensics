"""Small KCC20 token-state decoders and balance reconstruction helpers."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Iterable, Mapping


def _opdata(value: str) -> bytes:
    prefix = "OpData 0x"
    if not value.startswith(prefix):
        raise ValueError(f"expected {prefix!r}")
    return bytes.fromhex(value[len(prefix) :])


@dataclass(frozen=True)
class TokenState:
    outpoint: str
    owner_identifier_hex: str
    owner_type_code: int
    amount: int
    flags: int
    created_daa: int | None = None
    spent_transaction_id: str | None = None


def decode_revealed_token_state(payload: Mapping[str, Any]) -> TokenState:
    asm = payload.get("revealed_asm") or []
    if len(asm) < 4:
        raise ValueError("revealed token state has fewer than four pushes")
    return TokenState(
        outpoint=str(payload["outpoint"]),
        owner_identifier_hex=_opdata(str(asm[0])).hex(),
        owner_type_code=int.from_bytes(_opdata(str(asm[1])), "little"),
        amount=int.from_bytes(_opdata(str(asm[2])), "little"),
        flags=int.from_bytes(_opdata(str(asm[3])), "little"),
        created_daa=int(payload["created_daa"]) if payload.get("created_daa") is not None else None,
        spent_transaction_id=payload.get("spent_txid"),
    )


def live_token_balance(states: Iterable[TokenState]) -> int:
    """Sum only unspent token UTXOs; duplicate outpoints are rejected."""
    by_outpoint: dict[str, TokenState] = {}
    for state in states:
        prior = by_outpoint.get(state.outpoint)
        if prior is not None and prior != state:
            raise ValueError(f"conflicting token state for {state.outpoint}")
        by_outpoint[state.outpoint] = state
    return sum(state.amount for state in by_outpoint.values() if state.spent_transaction_id is None)

