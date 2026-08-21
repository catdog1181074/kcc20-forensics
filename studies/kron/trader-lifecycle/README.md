# Trader lifecycle and exit tracing

## Question

How can a public KCC20 trader lifecycle be reconstructed from acquisition to
exit while keeping funding, proceeds, service interactions, and identity claims
strictly separate?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) transaction and address data;
- [Kascov](https://kascov.io/) token and covenant-event data;
- public KCC20 indexer data for discovery and cross-checking.

## Method

Build a token-event ledger, identify the spent outpoints funding acquisitions,
trace exact standard-output proceeds forward with hop limits, and stop or mark
paths at known service boundaries. Export each relationship with transaction
references and an attribution warning.

## Calibrated result

The template can establish publicly observable transaction lineage and exit
mechanics. It cannot establish the natural person, customer account, motive, or
beneficiary behind an address or service endpoint.

## Limitations

Cross-chain activity, custodial records, off-chain agreements, and unobserved
transactions are outside the public-chain evidence.

## Reproduction

```bash
kcc20-forensics trace-proceeds <PUBLIC_TRANSACTION_CORPUS_JSON> <ADDRESS> \
  --max-hops 3
```

## Reusable tool demonstrated

Token ledger reconstruction, spent-outpoint tracing, forward proceeds tracing,
and graph export.
