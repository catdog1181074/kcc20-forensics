"""Market-level flow summaries and mechanical whale stress calculations."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from typing import Iterable

from .amm import FeeSchedule, quote_exact_input, spot_price


@dataclass(frozen=True)
class MarketFlow:
    side: str
    kas_sompi: int
    token: int


def summarize_flows(rows: Iterable[MarketFlow]) -> dict[str, int]:
    result = {"buy_kas_sompi": 0, "buy_token": 0, "sell_kas_sompi": 0, "sell_token": 0}
    for row in rows:
        if row.side not in {"buy", "sell"}:
            raise ValueError("flow side must be buy or sell")
        result[f"{row.side}_kas_sompi"] += row.kas_sompi
        result[f"{row.side}_token"] += row.token
    return result


def mechanical_token_sale(
    kas_reserve_sompi: int,
    token_reserve: int,
    token_in: int,
    fees: FeeSchedule = FeeSchedule(),
) -> dict[str, Decimal | int]:
    before = spot_price(kas_reserve_sompi, token_reserve)
    quote = quote_exact_input(token_reserve, kas_reserve_sompi, token_in, fees)
    after = spot_price(quote.reserve_out_after, quote.reserve_in_after)
    return {
        "token_in": token_in,
        "kas_sompi_out": quote.amount_out,
        "price_before": before,
        "price_after": after,
        "price_change_percent": (after / before - Decimal(1)) * Decimal(100),
    }

