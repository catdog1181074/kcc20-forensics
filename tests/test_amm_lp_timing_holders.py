from __future__ import annotations

from datetime import datetime, timedelta, timezone
from decimal import Decimal

import pytest

from kcc20_forensics.amm import FeeSchedule, price_impact_percent, quote_exact_input, spot_price
from kcc20_forensics.holders import HolderBalance, concentration, holder_turnover, supply_overhang
from kcc20_forensics.lp import impermanent_loss, remove_liquidity, removable_fraction
from kcc20_forensics.markets import MarketFlow, mechanical_token_sale, summarize_flows
from kcc20_forensics.timing import inter_event_seconds, sample_coefficient_of_variation, target_band_counts


def test_fee_schedule_and_quote_rounding():
    quote = quote_exact_input(1_000_000, 2_000_000, 10_000, FeeSchedule(70, 10, 20))
    assert (quote.protocol_fee, quote.creator_fee, quote.retained_lp_fee) == (70, 10, 20)
    assert quote.reserve_in_after == 1_009_920
    assert quote.amount_out == 19_605


def test_invalid_fee_schedule_rejected():
    with pytest.raises(ValueError):
        FeeSchedule(9_999, 1, 0)


def test_spot_and_impact_use_decimal():
    before = spot_price(100_000_000_000, 10_000)
    after = spot_price(110_000_000_000, 10_000)
    assert before == Decimal("0.1")
    assert price_impact_percent(before, after) == Decimal(10)


def test_locked_share_floor_and_integer_removal():
    result = remove_liquidity(1_000_000, 2_000, 1_000, 250, locked_shares=500)
    assert (result.kas_sompi_out, result.token_out, result.shares_after) == (250_000, 500, 750)
    with pytest.raises(ValueError, match="locked"):
        remove_liquidity(1_000_000, 2_000, 1_000, 501, locked_shares=500)


def test_removable_fraction_is_not_nominal_fee_fraction():
    assert removable_fraction(1_281_169, 1_000_000) == Decimal(281_169) / Decimal(1_281_169)


def test_impermanent_loss_is_zero_without_price_change():
    assert impermanent_loss(Decimal(1)) == 0


def test_timing_metrics():
    assert sample_coefficient_of_variation([100, 100, 100]) == 0
    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    assert inter_event_seconds([start + timedelta(seconds=5), start]) == (5.0,)
    assert target_band_counts([850, 899, 1000], [900], absolute_tolerance=51)[0]["count"] == 2


def test_holder_metrics():
    before = [HolderBalance("A", 70), HolderBalance("B", 30)]
    after = [HolderBalance("A", 60), HolderBalance("C", 40)]
    assert concentration(before, top_n=1) == Decimal("0.7")
    assert holder_turnover(before, after) == Decimal(2) / Decimal(3)
    assert supply_overhang(25, 100) == Decimal("0.25")


def test_market_flow_and_sale_stress():
    summary = summarize_flows([MarketFlow("buy", 100, 10), MarketFlow("sell", 50, 5)])
    assert summary["buy_kas_sompi"] == 100
    stress = mechanical_token_sale(1_000_000_000_000, 10_000_000, 1_000_000)
    assert stress["kas_sompi_out"] > 0
    assert stress["price_change_percent"] < 0

