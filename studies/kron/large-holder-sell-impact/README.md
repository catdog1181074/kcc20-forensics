# Large-holder sell impact

## Question

What mechanical market impact can be modeled from public large-holder sales and
AMM reserve state without attributing the holder or predicting future trading?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) transactions and balances;
- [Kascov](https://kascov.io/) public pool state and token events;
- public KCC20 holder and market data where available.

## Method

Construct a fixed-cutoff holder and sale ledger, reconcile observed reserve
transitions, and run declared constant-product stress scenarios. Separate
observed transactions from modeled no-absorption or partial-absorption cases.

## Calibrated result

The template reports historical holder turnover and scenario-specific mechanical
price/reserve sensitivity. It does not identify the holder, claim a trading
purpose, or forecast future price or liquidity.

## Limitations

Counterfactual scenarios omit future liquidity changes, external orders,
sequencing conditions, and changing market behavior. They are sensitivity
analyses, not predictions.

## Reproduction

```bash
kcc20-forensics market-impact <KAS_RESERVE_SOMPI> <TOKEN_RESERVE> <TOKEN_IN>
```

## Reusable tool demonstrated

Holder snapshots, sale-ledger reconstruction, AMM stress testing, and
clearly separated observed-versus-modeled reporting.
