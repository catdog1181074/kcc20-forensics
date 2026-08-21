"""Public API for evidence-bounded Kaspa and KCC20 analysis."""

from .evidence import EvidenceClass, RelationshipEvidence
from .transactions import Transaction, normalize_transaction

__all__ = [
    "EvidenceClass",
    "RelationshipEvidence",
    "Transaction",
    "normalize_transaction",
]

__version__ = "0.1.0"

