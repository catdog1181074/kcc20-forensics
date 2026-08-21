from __future__ import annotations

from kcc20_forensics.clustering import common_input_evidence, direct_transfer_evidence
from kcc20_forensics.screening import OrderedTrade, detect_brackets, permutation_bracket_counts
from kcc20_forensics.services import ServiceBoundary, ServiceKind, ServiceRegistry
from kcc20_forensics.tracing import trace_addresses
from kcc20_forensics.transactions import normalize_transaction
from kcc20_forensics.utxo import Outpoint, find_spending_transaction, trace_outpoints
from kcc20_forensics.wallets import resolve_signed_trade_wallet, running_kas_balance


def transaction(txid, previous_txid, sender, receiver, amount, timestamp):
    return normalize_transaction({
        "transaction_id": txid,
        "accepting_block_time": timestamp,
        "inputs": [{
            "previous_outpoint_hash": previous_txid,
            "previous_outpoint_index": 0,
            "previous_outpoint_address": sender,
            "previous_outpoint_amount": amount + 1,
        }],
        "outputs": [{"index": 0, "script_public_key_address": receiver, "amount": amount}],
    })


def corpus():
    origin = transaction("aa" * 32, "00" * 32, "source", "hub", 100, 1)
    onward = transaction("bb" * 32, "aa" * 32, "hub", "exchange", 99, 2)
    return origin, onward


def test_find_unique_spender():
    rows = corpus()
    assert find_spending_transaction(rows, Outpoint("aa" * 32, 0)).transaction_id == "bb" * 32


def test_forward_outpoint_trace_preserves_service_stop():
    registry = ServiceRegistry([
        ServiceBoundary("exchange", "Example", ServiceKind.CENTRALIZED_EXCHANGE, "public")
    ])
    steps = trace_outpoints(corpus(), [Outpoint("aa" * 32, 0)], direction="forward", max_hops=3, services=registry)
    assert len(steps) == 1
    assert steps[0].stopped_at_service


def test_address_trace_is_deterministic_and_stops():
    registry = ServiceRegistry([
        ServiceBoundary("exchange", "Example", ServiceKind.CENTRALIZED_EXCHANGE, "public")
    ])
    forward = trace_addresses(reversed(corpus()), ["source"], direction="forward", max_hops=3, services=registry)
    assert [row.transaction_id for row in forward] == ["aa" * 32, "bb" * 32]
    assert forward[-1].stopped_at_service


def test_running_wallet_balance():
    ledger = running_kas_balance(corpus(), "hub")
    assert [row.balance_sompi for row in ledger] == [100, 0]


def test_signed_trade_resolution(public_transaction_payload):
    transaction = normalize_transaction(public_transaction_payload)
    result = resolve_signed_trade_wallet(transaction, "buy")
    assert result.address == "kaspa:qzj9krswlhhx5ec5gf5mgkljppz73cu24guyg5ccgz7pngtqnagpq9yh0hu2s"
    assert "not a person" in result.limitation


def test_common_input_and_transfer_return_evidence_not_owner_boolean():
    transaction = normalize_transaction({
        "transaction_id": "cc" * 32,
        "inputs": [
            {"previous_outpoint_hash": "aa" * 32, "previous_outpoint_index": 0,
             "previous_outpoint_address": "A", "previous_outpoint_amount": 7},
            {"previous_outpoint_hash": "bb" * 32, "previous_outpoint_index": 0,
             "previous_outpoint_address": "B", "previous_outpoint_amount": 5},
        ],
        "outputs": [{"index": 0, "script_public_key_address": "B", "amount": 11}],
    })
    assert common_input_evidence([transaction], "A", "B")[0].relationship_type == "common_input_spend"
    assert direct_transfer_evidence([transaction], "A", "B")[0].relationship_type == "direct_kas_transfer"


def test_structural_bracket_is_labeled_candidate():
    rows = [
        OrderedTrade("a", "X", "buy", 10), OrderedTrade("b", "Y", "buy", 50),
        OrderedTrade("c", "X", "sell", 10),
    ]
    candidate = detect_brackets(rows)[0]
    assert candidate.address == "X"
    assert "does not establish" in candidate.limitation


def test_permutation_control_is_seeded():
    rows = [
        OrderedTrade("a", "X", "buy", 10), OrderedTrade("b", "Y", "buy", 50),
        OrderedTrade("c", "X", "sell", 10), OrderedTrade("d", "Z", "buy", 1),
    ]
    assert permutation_bracket_counts(rows, iterations=10, seed=7) == permutation_bracket_counts(rows, iterations=10, seed=7)

