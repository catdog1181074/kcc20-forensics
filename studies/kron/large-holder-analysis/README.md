# Large-holder analysis

## Question

What can public KCC20 events and standard Kaspa transactions establish about a
large holder's acquisition, balance changes, liquidation, and observable
funding or proceeds paths?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) transaction and address endpoints;
- [Kascov](https://kascov.io/) covenant and token-event data;
- public KCC20 indexer data where available, cross-checked against raw
  transactions.

## Method

Normalize complete accessible transactions, reconstruct token and KAS ledgers
in integer units, resolve spent outpoints, and classify outputs as
owner-directed, protocol-directed, service-boundary, or unresolved. Test
common-input spends and direct transfers before describing any relationship.

## Calibrated result

The study is a template until deterministic public fixtures are added. It is
designed to report transaction roles, balances, and directly evidenced paths;
it does not infer controller identity or independence from observed behavior.

## Limitations

Accessible address history can be incomplete, service labels identify
infrastructure rather than customers, and absence of a direct link is not proof
of independence.

## Reproduction

```bash
kcc20-forensics holders <PUBLIC_HOLDER_SNAPSHOT_JSON> --top-n 10
kcc20-forensics trace-funding <PUBLIC_TRANSACTION_CORPUS_JSON> <ADDRESS>
```

## Reusable tool demonstrated

`holders`, `address-history`, `trace-funding`, `trace-proceeds`, and evidence
classification.
