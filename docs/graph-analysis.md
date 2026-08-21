# Graph Analysis

Graph exports describe observed, evidence-bounded relationships between
on-chain entities.  They are aids for inspection and reproducible analysis,
not identity-resolution products.

## Minimal schema

Use stable identifiers and preserve source provenance for every record.

| Object | Required fields |
|---|---|
| Node | `node_id`, `entity_type`, `address_or_subject`, `label`, `label_source`, `label_confidence`, `first_observed`, `last_observed` |
| Edge | `edge_id`, `source_id`, `target_id`, `relation_type`, `asset`, `amount_atomic`, `transaction_id`, `timestamp`, `evidence_id`, `direction`, `confidence` |
| Evidence | `evidence_id`, `source_type`, `public_reference`, `retrieved_at`, `analysis_cutoff`, `method`, `limitations` |

Use full canonical addresses and transaction identifiers in substantive
machine-readable exports.  Keep display shortening in the visualization layer
only; it must never replace the exported identifier.

## Relation types and controls

`transfer`, `common_input`, `funding_path`, `proceeds_path`, `service_boundary`,
and `protocol_output` are evidence types, not conclusions about ownership.
Edges must distinguish direct observations from derived paths.  Derived paths
must carry traversal depth, selection rule, stopping rule, and excluded
branches where applicable.

Service-boundary edges end customer attribution.  A cluster may be rendered as
an analytic grouping only when its membership rule, evidence, uncertainty, and
scope are supplied.  Never convert shared infrastructure, temporal proximity,
or a visual layout into a claim of common control.

## Visual safeguards

- Make direction, asset, amount units, time window, and cutoff visible.
- Use neutral labels for unresolved subjects and show label provenance.
- Do not use color, size, adjacency, or a cluster hull to imply identity,
  culpability, intent, or causation.
- Separate observed edges from inferred/path-derived edges visually and in
  exported fields.
- Include a legend, methodology link, and limitations near every figure.
- Ensure filters, aggregation, and omitted edges are disclosed; a sparse view
  is not a complete transaction history.

