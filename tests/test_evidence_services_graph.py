from __future__ import annotations

import json

import pytest

from kcc20_forensics.evidence import EvidenceClass, RelationshipEvidence
from kcc20_forensics.graph import EvidenceGraph, GraphEdge, GraphNode, write_json
from kcc20_forensics.services import ServiceBoundary, ServiceKind, ServiceRegistry


def test_service_evidence_requires_boundary():
    with pytest.raises(ValueError, match="service_boundary"):
        RelationshipEvidence("A", "B", "shared_exchange", EvidenceClass.SERVICE_LEVEL,
                             attribution_warning="not identity")


def test_behavioral_evidence_requires_warning():
    with pytest.raises(ValueError, match="warning"):
        RelationshipEvidence("A", "B", "same_timing", EvidenceClass.BEHAVIORAL)


def test_non_strong_evidence_does_not_support_ownership():
    row = RelationshipEvidence(
        "A", "B", "direct_kas_transfer", EvidenceClass.DIRECT_TRANSACTIONAL,
        attribution_warning="transfer is not ownership",
    )
    assert not row.supports_common_ownership


def test_common_input_is_eligible_but_not_a_declaration():
    row = RelationshipEvidence("A", "B", "common_input_spend", EvidenceClass.DIRECT_STRONG)
    assert row.supports_common_ownership


def test_service_registry_stops_at_exchange():
    registry = ServiceRegistry([
        ServiceBoundary("exchange", "Example Exchange", ServiceKind.CENTRALIZED_EXCHANGE,
                        "https://example.invalid/public-label")
    ])
    assert registry.require_stop("exchange")
    assert not registry.require_stop("unknown")


def test_graph_requires_all_endpoints():
    graph = EvidenceGraph((GraphNode("A"),), (
        GraphEdge("A", "B", "behavior", EvidenceClass.BEHAVIORAL,
                  attribution_warning="behavior is not identity"),
    ))
    with pytest.raises(ValueError, match="lacks a node"):
        graph.validate()


def test_graph_json_contains_global_warning(tmp_path):
    graph = EvidenceGraph(
        (GraphNode("A"), GraphNode("B")),
        (GraphEdge("A", "B", "direct_kas_transfer", EvidenceClass.DIRECT_TRANSACTIONAL,
                   transaction_ids=("ab" * 32,), attribution_warning="transfer is not identity"),),
    )
    target = tmp_path / "graph.json"
    write_json(graph, target)
    payload = json.loads(target.read_text())
    assert "do not establish common ownership" in payload["warning"]
    assert payload["edges"][0]["transaction_ids"] == ["ab" * 32]

