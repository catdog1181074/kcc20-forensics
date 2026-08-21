# LP economics

## Question

How can public AMM data distinguish nominal swap fees, pool-retained value,
locked liquidity, removable liquidity, and realized position outcomes?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) transaction data;
- [Kascov](https://kascov.io/) public pool, share, and covenant state;
- public protocol source/documentation for parameter interpretation.

## Method

Reconstruct pool and LP-share lineage, validate add/remove arithmetic, separate
locked from voluntarily removable shares, calculate the value retained in the
pool, and compare frozen historical entry/exit outcomes with clearly stated
assumptions.

## Calibrated result

The template measures historical mechanics over a fixed range. It does not
predict future volume, yield, price, or investment outcomes.

## Limitations

Position results depend on entry/exit time, fees, pool version, incomplete
history risk, and market conditions. Annualized values are not guaranteed yield.

## Reproduction

```bash
kcc20-forensics lp-history <PUBLIC_LP_EVENTS_JSON>
```

## Reusable tool demonstrated

LP add/remove accounting, locked/removable share analysis, fee routing,
impermanent-loss decomposition, and reproducible backtests.
