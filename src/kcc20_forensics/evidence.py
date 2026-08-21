"""Evidence classifications that prevent relationship graphs becoming identity claims."""

from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum


class EvidenceClass(StrEnum):
    DIRECT_STRONG = "DIRECT_STRONG"
    DIRECT_TRANSACTIONAL = "DIRECT_TRANSACTIONAL"
    INDIRECT = "INDIRECT"
    SERVICE_LEVEL = "SERVICE_LEVEL"
    PROTOCOL_ONLY = "PROTOCOL_ONLY"
    BEHAVIORAL = "BEHAVIORAL"
    UNRESOLVED = "UNRESOLVED"


OWNERSHIP_SAFE = frozenset({EvidenceClass.DIRECT_STRONG})


@dataclass(frozen=True)
class RelationshipEvidence:
    subject_address: str
    comparison_address: str
    relationship_type: str
    evidence_class: EvidenceClass
    transaction_ids: tuple[str, ...] = ()
    first_seen: str | None = None
    last_seen: str | None = None
    service_boundary: bool = False
    attribution_warning: str = ""

    def __post_init__(self) -> None:
        if self.subject_address == self.comparison_address and self.relationship_type != "same_address":
            raise ValueError("same endpoints must use relationship_type='same_address'")
        if self.evidence_class is EvidenceClass.SERVICE_LEVEL and not self.service_boundary:
            raise ValueError("SERVICE_LEVEL evidence must mark service_boundary=true")
        if self.evidence_class not in OWNERSHIP_SAFE and not self.attribution_warning:
            raise ValueError("non-strong evidence requires an attribution warning")

    @property
    def supports_common_ownership(self) -> bool:
        """Only strong technical evidence is eligible; interpretation remains external."""
        return self.evidence_class in OWNERSHIP_SAFE


DEFAULT_WARNINGS = {
    EvidenceClass.DIRECT_TRANSACTIONAL: "A direct transfer does not by itself identify common control.",
    EvidenceClass.INDIRECT: "An indirect path is association evidence, not identity evidence.",
    EvidenceClass.SERVICE_LEVEL: "Shared custodial or swap infrastructure cannot identify the same customer.",
    EvidenceClass.PROTOCOL_ONLY: "Protocol-directed outputs do not establish an owner-directed relationship.",
    EvidenceClass.BEHAVIORAL: "Similar timing or amounts do not establish a shared operator.",
    EvidenceClass.UNRESOLVED: "The public evidence does not resolve attribution.",
}

