"""Evidence-aware graph schema and deterministic JSON/CSV export."""

from __future__ import annotations

import csv
from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Iterable

from .evidence import EvidenceClass


@dataclass(frozen=True)
class GraphNode:
    address: str
    balance: int | None = None
    token_id: str | None = None
    label: str | None = None
    service_classification: str | None = None


@dataclass(frozen=True)
class GraphEdge:
    source: str
    target: str
    relationship_type: str
    evidence_strength: EvidenceClass
    transaction_ids: tuple[str, ...] = ()
    amount_sompi: int | None = None
    token_amount: int | None = None
    first_seen: str | None = None
    last_seen: str | None = None
    service_boundary: bool = False
    attribution_warning: str = ""

    def __post_init__(self) -> None:
        if self.evidence_strength is EvidenceClass.SERVICE_LEVEL and not self.service_boundary:
            raise ValueError("service-level edges must set service_boundary")
        if self.evidence_strength is not EvidenceClass.DIRECT_STRONG and not self.attribution_warning:
            raise ValueError("non-strong graph edges require attribution_warning")


@dataclass(frozen=True)
class EvidenceGraph:
    nodes: tuple[GraphNode, ...]
    edges: tuple[GraphEdge, ...]

    def validate(self) -> None:
        addresses = [node.address for node in self.nodes]
        if len(addresses) != len(set(addresses)):
            raise ValueError("duplicate graph node")
        known = set(addresses)
        for edge in self.edges:
            if edge.source not in known or edge.target not in known:
                raise ValueError("edge endpoint lacks a node")

    def as_dict(self) -> dict:
        self.validate()
        return {
            "schema_version": "1.0",
            "nodes": [asdict(node) for node in sorted(self.nodes, key=lambda row: row.address)],
            "edges": [
                {**asdict(edge), "evidence_strength": edge.evidence_strength.value}
                for edge in sorted(
                    self.edges,
                    key=lambda row: (row.source, row.target, row.relationship_type),
                )
            ],
            "warning": "Visual proximity, bubble size, and edge thickness do not establish common ownership.",
        }


def write_json(graph: EvidenceGraph, path: Path) -> None:
    path.write_text(json.dumps(graph.as_dict(), indent=2, sort_keys=True) + "\n", encoding="utf-8")


def write_csv(graph: EvidenceGraph, directory: Path) -> None:
    graph.validate()
    directory.mkdir(parents=True, exist_ok=True)
    node_rows = [asdict(row) for row in sorted(graph.nodes, key=lambda row: row.address)]
    edge_rows = []
    for row in sorted(graph.edges, key=lambda item: (item.source, item.target, item.relationship_type)):
        payload = asdict(row)
        payload["evidence_strength"] = row.evidence_strength.value
        payload["transaction_ids"] = ";".join(row.transaction_ids)
        edge_rows.append(payload)
    for name, rows in (("nodes.csv", node_rows), ("edges.csv", edge_rows)):
        if not rows:
            continue
        with (directory / name).open("w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)

