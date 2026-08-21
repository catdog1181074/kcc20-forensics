# Evidence-aware graph export

This example demonstrates the JSON schema used for BubbleMaps-like, Cytoscape,
or Gephi consumers.

```bash
kcc20-forensics graph example_graph.json validated-graph.json
kcc20-forensics graph --csv-output example_graph.json graph-csv
```

Nodes can carry address, balance, token ID, label, and service classification.
Edges carry relationship type separately from evidence strength, transaction
IDs, exact amounts, time bounds, a service-boundary flag, and an attribution
warning.

## Visual safety

Bubble size can represent a disclosed balance. Edge thickness can represent an
exact transfer amount or event count. Neither may be labeled or styled as
common ownership unless the underlying edge is supported by appropriate direct
evidence and a human analysis makes that bounded interpretation.

In particular, shared exchange, exchange consolidator, swap service, protocol
interaction, timing, amount, or strategy edges must remain visibly distinct
from common-input evidence. Layout proximity is not attribution.
