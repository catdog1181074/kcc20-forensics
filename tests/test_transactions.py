from __future__ import annotations

import pytest

from kcc20_forensics.transactions import Outpoint, deduplicate_transactions, normalize_transaction, sompi_to_kas


def test_public_transaction_exact_fee(public_transaction_payload):
    transaction = normalize_transaction(public_transaction_payload)
    assert transaction.fee_sompi == 26_550_720
    assert sompi_to_kas(transaction.fee_sompi) == "0.26550720"


def test_public_transaction_signed_buyer_flow(public_transaction_payload):
    transaction = normalize_transaction(public_transaction_payload)
    address = "kaspa:qzj9krswlhhx5ec5gf5mgkljppz73cu24guyg5ccgz7pngtqnagpq9yh0hu2s"
    assert transaction.address_net_sompi(address) == -9_995_137_219_546


def test_outputs_exceed_inputs_is_rejected(public_transaction_payload):
    public_transaction_payload["outputs"][0]["amount"] += 100_000_000_000_000
    with pytest.raises(ValueError, match="outputs exceed"):
        normalize_transaction(public_transaction_payload)


def test_unresolved_previous_amount_is_rejected(public_transaction_payload):
    del public_transaction_payload["inputs"][0]["previous_outpoint_amount"]
    with pytest.raises(ValueError, match="missing integer field"):
        normalize_transaction(public_transaction_payload)


def test_outpoint_validates_hex_and_index():
    with pytest.raises(ValueError):
        Outpoint("bad", 0)
    with pytest.raises(ValueError):
        Outpoint("ab" * 32, -1)


def test_conflicting_duplicate_transaction_is_rejected(public_transaction_payload):
    left = normalize_transaction(public_transaction_payload)
    public_transaction_payload["accepting_block_time"] += 1
    right = normalize_transaction(public_transaction_payload)
    with pytest.raises(ValueError, match="conflicting records"):
        deduplicate_transactions([left, right])


@pytest.mark.parametrize(
    ("sompi", "expected"),
    [(0, "0.00000000"), (1, "0.00000001"), (-150_000_000, "-1.50000000")],
)
def test_exact_kas_display(sompi, expected):
    assert sompi_to_kas(sompi) == expected

