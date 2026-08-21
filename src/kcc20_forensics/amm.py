"""Integer constant-product AMM calculations with explicit fee routing."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

BPS_DENOMINATOR = 10_000


@dataclass(frozen=True)
class FeeSchedule:
    protocol_bps: int = 0
    creator_bps: int = 0
    retained_lp_bps: int = 0

    def __post_init__(self) -> None:
        values = (self.protocol_bps, self.creator_bps, self.retained_lp_bps)
        if any(value < 0 for value in values) or sum(values) >= BPS_DENOMINATOR:
            raise ValueError("invalid basis-point fee schedule")

    @property
    def total_bps(self) -> int:
        return self.protocol_bps + self.creator_bps + self.retained_lp_bps


@dataclass(frozen=True)
class SwapQuote:
    amount_in: int
    amount_out: int
    protocol_fee: int
    creator_fee: int
    retained_lp_fee: int
    reserve_in_after: int
    reserve_out_after: int


def quote_exact_input(
    reserve_in: int, reserve_out: int, amount_in: int, fees: FeeSchedule = FeeSchedule()
) -> SwapQuote:
    if min(reserve_in, reserve_out, amount_in) <= 0:
        raise ValueError("reserves and amount must be positive")
    protocol = amount_in * fees.protocol_bps // BPS_DENOMINATOR
    creator = amount_in * fees.creator_bps // BPS_DENOMINATOR
    retained = amount_in * fees.retained_lp_bps // BPS_DENOMINATOR
    effective = amount_in - protocol - creator - retained
    output = reserve_out * effective // (reserve_in + effective)
    if output <= 0 or output >= reserve_out:
        raise ValueError("swap output is outside valid reserve bounds")
    return SwapQuote(
        amount_in,
        output,
        protocol,
        creator,
        retained,
        reserve_in + effective + retained,
        reserve_out - output,
    )


def spot_price(kas_reserve_sompi: int, token_reserve: int) -> Decimal:
    if kas_reserve_sompi <= 0 or token_reserve <= 0:
        raise ValueError("reserves must be positive")
    return Decimal(kas_reserve_sompi) / Decimal(100_000_000) / Decimal(token_reserve)


def price_impact_percent(before: Decimal, after: Decimal) -> Decimal:
    if before <= 0:
        raise ValueError("before price must be positive")
    return (after / before - Decimal(1)) * Decimal(100)

