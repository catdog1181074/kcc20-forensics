"""Canonical Kaspa address parsing with explicit network selection."""

from __future__ import annotations

import re

from kaspa import Address

_STRUCTURAL = re.compile(r"^(kaspa|kaspatest|kaspadev|kaspasim):[a-z0-9]{61,63}$")


def normalize_address(value: str, *, network_prefix: str = "kaspa") -> str:
    normalized = value.strip().lower()
    if "..." in normalized or "…" in normalized:
        raise ValueError("shortened addresses are not admissible evidence")
    if not _STRUCTURAL.fullmatch(normalized):
        raise ValueError("malformed Kaspa address structure")
    try:
        parsed = Address(normalized)
    except Exception as exc:  # the extension currently raises a base Exception
        raise ValueError("invalid Kaspa address checksum or payload") from exc
    if parsed.prefix != network_prefix:
        raise ValueError(f"expected {network_prefix} address")
    if not Address.validate(normalized):
        raise ValueError("invalid Kaspa address checksum or payload")
    return parsed.to_string()


def is_canonical_address(value: str, *, network_prefix: str = "kaspa") -> bool:
    try:
        return normalize_address(value, network_prefix=network_prefix) == value.strip().lower()
    except (AttributeError, ValueError):
        return False
