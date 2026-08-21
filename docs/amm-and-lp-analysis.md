# AMM and LP analysis

The pure AMM API uses integer constant-product quotes with explicit protocol,
creator, and retained-LP basis-point components. A result is valid only for a
protocol whose public covenant or SDK semantics match the configured profile.

## Fee accounting

Separate:

- explicit owner-external protocol/creator outputs;
- value retained inside pool reserves;
- network fees;
- LP principal returned by a withdrawal.

Nominal LP fee basis points are not automatically economically removable. If a
permanent share floor participates in redemption accounting, the removable
fraction is `(total_shares - locked_shares) / total_shares`.

## LP shares

Liquidity removal uses integer floor division for each reserve:

```text
kas_out   = floor(kas_reserve * shares / total_shares)
token_out = floor(token_reserve * shares / total_shares)
```

The API rejects a withdrawal that would burn locked shares. Returned principal
is an asset conversion, not trading profit.

## Comparisons

Backtests must state entry time, fees, cash-flow convention, price source,
whether remaining assets are marked or fully liquidated, and the counterfactual
hold portfolio. Impermanent loss alone is not total LP return.

