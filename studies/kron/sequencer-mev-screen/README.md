# Sequencer and MEV screening

## Question

Can transaction order and linked covenant state identify structural bracketing
patterns that warrant further review, while avoiding claims beyond the public
evidence?

## Public data sources

- [Kaspa Explorer](https://explorer.kaspa.org/) accepted transaction pages;
- [Kaspa REST API](https://api.kaspa.org/) raw transactions;
- [Kascov](https://kascov.io/) public covenant state and lineage;
- public market/indexer data for discovery, checked against accepted chain data.

## Method

Reconstruct a complete ordered state chain, detect entry/external-flow/reverse
patterns under declared rules, calculate mechanical counterfactuals, and compare
observed rates with fixed-seed randomized or permutation controls.

## Calibrated result

Output rows are structural candidates, not findings of MEV, manipulation,
private order knowledge, coordination, intent, or identity. Candidate results
must include completeness checks and counterexamples.

## Limitations

Accepted-chain order alone cannot show mempool visibility, actor intent,
execution infrastructure, or off-chain arrangements. Incomplete state history
invalidates ordering conclusions.

## Reproduction

```bash
kcc20-forensics mev-screen <ORDERED_TRADES_JSON> --permutations 1000 --seed 7
```

## Reusable tool demonstrated

Covenant-state ordering, structural candidate detection, AMM counterfactuals,
permutation controls, and evidence-neutral graph exports.
