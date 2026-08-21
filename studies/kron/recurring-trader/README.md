# Recurring trader

## Question

Do repeatedly adjacent market trades resolve to one signed-flow address, and
what cadence, inventory, and net-flow properties can be measured without
assuming common control from visual trade adjacency?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) raw transactions;
- [Kascov](https://kascov.io/) public covenant state and event data;
- public KCC20 market/indexer responses, used as discovery data and verified
  from transaction inputs and outputs.

## Method

Detect candidate buy/sell sequences, decode each transaction, resolve the
address carrying each signed economic leg, then compute intervals, alternation,
inventory matching, and net KAS/token change for the resolved address.

## Calibrated result

This template demonstrates that adjacent trades may belong to different
addresses. A repeating, signed-flow-resolved sequence can be consistent with
automation, but it does not identify an operator or establish a strategy,
coordination, or intent.

## Limitations

Market feeds may be incomplete or reordered; token basis can be unknown; and
timing regularity is behavioral evidence rather than identity evidence.

## Reproduction

```bash
kcc20-forensics recurring-trader <PUBLIC_TRANSACTION_CORPUS_JSON> \
  <TRADE_SEQUENCE_JSON>
```

## Reusable tool demonstrated

Signed-flow trade classification, recurring-event detection, timing metrics,
and inventory accounting.
