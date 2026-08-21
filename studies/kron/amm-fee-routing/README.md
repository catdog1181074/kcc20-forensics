# AMM fee routing

## Question

How can accepted KCC20 AMM transitions be decoded to account for reserves,
constant-product changes, and explicit protocol and liquidity-related outputs?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) accepted transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) raw transaction data;
- [Kascov](https://kascov.io/) public pool/covenant state;
- public protocol documentation or source, used only as supplementary context.

## Method

Order linked pool-state UTXOs, decode reserve fields, classify each accepted
transition, reconcile input/output amounts in sompi, and calculate fee routing
from transaction facts and documented covenant parameters.

## Calibrated result

The included public fixture deterministically reproduces a transaction with
70,287,942,000,000 input sompi, 70,287,915,449,280 output sompi, and a
26,550,720-sompi network fee. The declared buyer address has a signed net flow
of -9,995,137,219,546 sompi (-99,951.37219546 KAS). These are transaction facts,
not a classification of each other output as protocol-, creator-, pool-, or
owner-directed. Such roles require a separately documented covenant-version
profile and linked state evidence.

## Limitations

Results depend on complete accepted-state lineage and version-specific covenant
decoding. Live endpoints and protocol parameters can change after capture.

## Reproduction

```bash
kcc20-forensics transaction-file \
  fixtures/public/kaspa_tx_d83b3ac5_normalized.json \
  --address kaspa:qzj9krswlhhx5ec5gf5mgkljppz73cu24guyg5ccgz7pngtqnagpq9yh0hu2s

# For a complete, version-profiled pool archive:
kcc20-forensics amm-history <PUBLIC_POOL_STATES_JSON>
kcc20-forensics amm-quote <RESERVE_IN> <RESERVE_OUT> <AMOUNT_IN> \
  --protocol-bps 70 --creator-bps 10 --retained-lp-bps 20
```

## Reusable tool demonstrated

Pool-state reconstruction, exact fee decomposition, invariant checks, and
transaction waterfall export.
