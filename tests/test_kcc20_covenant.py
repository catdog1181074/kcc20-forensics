from __future__ import annotations

import pytest

from kcc20_forensics.covenant import PoolState, decode_pool_state, order_state_chain, transition_type
from kcc20_forensics.kcc20 import decode_revealed_token_state, live_token_balance


def opdata(value: int, width: int = 8) -> str:
    return "OpData 0x" + value.to_bytes(width, "little").hex()


def test_token_state_little_endian_decode():
    state = decode_revealed_token_state({
        "outpoint": f"{'ab' * 32}:2",
        "revealed_asm": ["OpData 0x" + "cd" * 32, opdata(3, 1), opdata(21_000_000), opdata(0, 1)],
        "created_daa": 42,
        "spent_txid": None,
    })
    assert state.amount == 21_000_000
    assert state.owner_type_code == 3


def test_live_token_balance_deduplicates_identical_states():
    state = decode_revealed_token_state({
        "outpoint": f"{'ab' * 32}:2",
        "revealed_asm": ["OpData 0x" + "cd" * 32, opdata(3, 1), opdata(50), opdata(0, 1)],
    })
    assert live_token_balance([state, state]) == 50


def test_spent_token_utxo_not_in_live_balance():
    state = decode_revealed_token_state({
        "outpoint": f"{'ab' * 32}:2",
        "revealed_asm": ["OpData 0x" + "cd" * 32, opdata(3, 1), opdata(50), opdata(0, 1)],
        "spent_txid": "ef" * 32,
    })
    assert live_token_balance([state]) == 0


def test_pool_value_must_match_encoded_reserve():
    payload = {
        "outpoint": f"{'ab' * 32}:0", "created_daa": 1, "value": 2_000_000,
        "revealed_asm": [opdata(0), opdata(1), opdata(500)], "spent_txid": "cd" * 32,
    }
    with pytest.raises(ValueError, match="disagrees"):
        decode_pool_state(payload)


def state(txid, spent, kas, token, daa):
    return PoolState(f"{txid}:0", txid, 0, spent, daa, kas, token)


def test_state_chain_orders_by_spends_not_timestamps():
    a, b, c = "aa" * 32, "bb" * 32, "cc" * 32
    ordered = order_state_chain([state(c, None, 120, 80, 1), state(a, b, 100, 100, 3), state(b, c, 110, 90, 2)])
    assert [row.creating_transaction_id for row in ordered] == [a, b, c]
    assert transition_type(ordered[0], ordered[1]) == "buy"


def test_disconnected_state_chain_rejected():
    a, b = "aa" * 32, "bb" * 32
    with pytest.raises(ValueError):
        order_state_chain([state(a, None, 1, 1, 1), state(b, None, 1, 1, 2)])

