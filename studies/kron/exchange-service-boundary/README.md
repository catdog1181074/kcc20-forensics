# Exchange service-boundary interpretation

## Question

What does convergence at publicly labeled exchange infrastructure establish,
and what conclusions must remain unresolved?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) transactions and public labels;
- public address-label sources, recorded with source and retrieval time.

## Method

Trace exact owner-directed outputs to deposit and consolidation infrastructure,
record the label source, then classify the link as `SERVICE_LEVEL` and stop
customer-attribution traversal at the boundary.

## Calibrated result

Shared exchange or consolidator infrastructure can establish a common service
context. It does not establish the same customer, common ownership,
coordination, identity, or a common beneficiary.

## Limitations

Public labels can change or be incomplete, and exchange internal ledgers are not
public blockchain evidence.

## Reproduction

```bash
kcc20-forensics service-boundaries <PUBLIC_LABEL_REGISTRY_JSON> <ADDRESS>
```

## Reusable tool demonstrated

Service-boundary classification, forward tracing, attribution warnings, and
evidence-strength graph edges.
