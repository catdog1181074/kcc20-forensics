"""Relationship tests that return evidence instead of ownership declarations."""

from __future__ import annotations

from collections import defaultdict
from typing import Iterable

from .evidence import DEFAULT_WARNINGS, EvidenceClass, RelationshipEvidence
from .services import ServiceRegistry
from .transactions import Transaction


def common_input_evidence(
    transactions: Iterable[Transaction], left: str, right: str
) -> tuple[RelationshipEvidence, ...]:
    txids = tuple(
        sorted(
            transaction.transaction_id
            for transaction in transactions
            if {left, right}.issubset(set(transaction.input_addresses))
        )
    )
    if not txids:
        return ()
    return (
        RelationshipEvidence(
            left,
            right,
            "common_input_spend",
            EvidenceClass.DIRECT_STRONG,
            transaction_ids=txids,
        ),
    )


def direct_transfer_evidence(
    transactions: Iterable[Transaction], left: str, right: str
) -> tuple[RelationshipEvidence, ...]:
    txids = tuple(
        sorted(
            transaction.transaction_id
            for transaction in transactions
            if left in transaction.input_addresses and right in transaction.output_addresses
        )
    )
    if not txids:
        return ()
    return (
        RelationshipEvidence(
            left,
            right,
            "direct_kas_transfer",
            EvidenceClass.DIRECT_TRANSACTIONAL,
            transaction_ids=txids,
            attribution_warning=DEFAULT_WARNINGS[EvidenceClass.DIRECT_TRANSACTIONAL],
        ),
    )


def shared_counterparty_evidence(
    transactions: Iterable[Transaction], left: str, right: str, services: ServiceRegistry
) -> tuple[RelationshipEvidence, ...]:
    neighbors: dict[str, set[str]] = defaultdict(set)
    for transaction in transactions:
        participants = set(transaction.input_addresses) | set(transaction.output_addresses)
        for subject in (left, right):
            if subject in participants:
                neighbors[subject].update(participants - {subject})
    result = []
    for address in sorted(neighbors[left] & neighbors[right]):
        service = services.get(address)
        evidence_class = EvidenceClass.SERVICE_LEVEL if service else EvidenceClass.INDIRECT
        result.append(
            RelationshipEvidence(
                left,
                right,
                "shared_service_counterparty" if service else "shared_nonservice_counterparty",
                evidence_class,
                service_boundary=service is not None,
                attribution_warning=DEFAULT_WARNINGS[evidence_class],
            )
        )
    return tuple(result)

