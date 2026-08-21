# KRON case studies

These examples arose from analysis of public KRON and Kaspa data and show how
the toolkit's general forensic methods can be applied. Most are methodology
templates rather than complete published dossiers. The AMM fee-routing example
currently includes a deterministic frozen public transaction fixture.

All conclusions are bounded by public data and the project's
[evidence standards](../../docs/evidence-standards.md). Weak graph links,
service convergence, timing similarity, and transaction adjacency must not be
used to infer identity or common ownership.

- [`large-holder-analysis`](large-holder-analysis/) — reconstruct holder
  balances, liquidation, and bounded funding/proceeds evidence.
- [`recurring-trader`](recurring-trader/) — resolve signed trade flows before
  analyzing cadence or inventory.
- [`trader-lifecycle`](trader-lifecycle/) — trace an acquisition-to-exit
  lifecycle while preserving attribution boundaries.
- [`exchange-service-boundary`](exchange-service-boundary/) — demonstrate why
  shared custodial infrastructure does not identify a customer.
- [`amm-fee-routing`](amm-fee-routing/) — reconcile transaction and pool fee
  flows, including the frozen deterministic example.
- [`lp-economics`](lp-economics/) — separate LP shares, locked liquidity,
  removable value, and modeled outcomes.
- [`sequencer-mev-screen`](sequencer-mev-screen/) — screen structural ordering
  candidates without turning them into misconduct findings.
- [`large-holder-sell-impact`](large-holder-sell-impact/) — model mechanical
  AMM sensitivity without attribution or prediction.
