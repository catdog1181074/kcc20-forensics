from __future__ import annotations

import pytest

from kcc20_forensics.addresses import is_canonical_address, normalize_address


MAINNET_ADDRESS = (
    "kaspa:qzj9krswlhhx5ec5gf5mgkljppz73cu24guyg5ccgz7pngtqnagpq9yh0hu2s"
)


def test_canonical_address_round_trip():
    assert normalize_address(MAINNET_ADDRESS) == MAINNET_ADDRESS
    assert is_canonical_address(MAINNET_ADDRESS)


@pytest.mark.parametrize(
    "value",
    [
        "kaspa:qzj9...0hu2s",
        MAINNET_ADDRESS[:-1] + "x",
        MAINNET_ADDRESS.replace("kaspa:", "kaspatest:"),
    ],
)
def test_shortened_checksum_and_wrong_network_addresses_are_rejected(value):
    with pytest.raises(ValueError):
        normalize_address(value)
