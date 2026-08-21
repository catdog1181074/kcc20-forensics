"""Token-holder concentration, turnover, and supply-overhang metrics."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable


@dataclass(frozen=True)
class HolderBalance:
    address: str
    balance: int


def concentration(rows: Iterable[HolderBalance], *, top_n: int) -> Decimal:
    balances = sorted((row.balance for row in rows), reverse=True)
    if top_n <= 0 or any(balance < 0 for balance in balances):
        raise ValueError("invalid concentration inputs")
    total = sum(balances)
    if total == 0:
        return Decimal(0)
    return Decimal(sum(balances[:top_n])) / Decimal(total)


def holder_turnover(before: Iterable[HolderBalance], after: Iterable[HolderBalance]) -> Decimal:
    left = {row.address for row in before if row.balance > 0}
    right = {row.address for row in after if row.balance > 0}
    union = left | right
    if not union:
        return Decimal(0)
    return Decimal(len(left ^ right)) / Decimal(len(union))


def supply_overhang(balance: int, circulating_supply: int) -> Decimal:
    if balance < 0 or circulating_supply <= 0 or balance > circulating_supply:
        raise ValueError("invalid supply-overhang inputs")
    return Decimal(balance) / Decimal(circulating_supply)

