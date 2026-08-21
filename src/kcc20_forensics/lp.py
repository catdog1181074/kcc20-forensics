"""LP-share arithmetic, locked-liquidity accounting, and IL comparison."""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from math import isqrt


@dataclass(frozen=True)
class LiquidityRemoval:
    shares_burned: int
    kas_sompi_out: int
    token_out: int
    shares_after: int
    kas_sompi_after: int
    token_after: int


def initial_shares(kas_sompi: int, token: int, *, locked_shares: int = 0) -> int:
    if min(kas_sompi, token) <= 0 or locked_shares < 0:
        raise ValueError("invalid initial-liquidity values")
    minted = isqrt(kas_sompi * token)
    if minted <= locked_shares:
        raise ValueError("initial liquidity does not exceed locked-share floor")
    return minted


def removable_fraction(total_shares: int, locked_shares: int) -> Decimal:
    if total_shares <= 0 or not 0 <= locked_shares <= total_shares:
        raise ValueError("invalid share supply")
    return Decimal(total_shares - locked_shares) / Decimal(total_shares)


def remove_liquidity(
    kas_sompi: int,
    token: int,
    total_shares: int,
    shares: int,
    *,
    locked_shares: int = 0,
) -> LiquidityRemoval:
    if min(kas_sompi, token, total_shares, shares) <= 0:
        raise ValueError("reserves and shares must be positive")
    if shares > total_shares - locked_shares:
        raise ValueError("withdrawal would burn locked shares")
    kas_out = kas_sompi * shares // total_shares
    token_out = token * shares // total_shares
    return LiquidityRemoval(
        shares,
        kas_out,
        token_out,
        total_shares - shares,
        kas_sompi - kas_out,
        token - token_out,
    )


def impermanent_loss(price_ratio: Decimal) -> Decimal:
    if price_ratio <= 0:
        raise ValueError("price ratio must be positive")
    return Decimal(2) * price_ratio.sqrt() / (Decimal(1) + price_ratio) - Decimal(1)

