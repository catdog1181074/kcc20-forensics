"""Structural market-order screens that produce candidates, never accusations."""

from __future__ import annotations

from dataclasses import dataclass
import random
from typing import Iterable, Sequence


@dataclass(frozen=True)
class OrderedTrade:
    transaction_id: str
    address: str | None
    side: str
    amount: int
    timestamp_ms: int | None = None


@dataclass(frozen=True)
class BracketCandidate:
    entry_transaction_id: str
    middle_transaction_id: str
    exit_transaction_id: str
    address: str
    limitation: str = (
        "A structural bracket is a screening candidate; state order is not mempool arrival order "
        "and does not establish strategy, coordination, harm, or intent."
    )


def detect_brackets(trades: Sequence[OrderedTrade]) -> tuple[BracketCandidate, ...]:
    result = []
    for entry, middle, exit_trade in zip(trades, trades[1:], trades[2:]):
        if (
            entry.address
            and entry.address == exit_trade.address
            and entry.address != middle.address
            and entry.side != exit_trade.side
        ):
            result.append(
                BracketCandidate(
                    entry.transaction_id,
                    middle.transaction_id,
                    exit_trade.transaction_id,
                    entry.address,
                )
            )
    return tuple(result)


def permutation_bracket_counts(
    trades: Sequence[OrderedTrade], *, iterations: int, seed: int
) -> tuple[int, ...]:
    if iterations <= 0:
        raise ValueError("iterations must be positive")
    generator = random.Random(seed)
    result = []
    for _ in range(iterations):
        shuffled = list(trades)
        generator.shuffle(shuffled)
        result.append(len(detect_brackets(shuffled)))
    return tuple(result)

