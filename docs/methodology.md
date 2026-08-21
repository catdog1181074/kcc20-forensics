# Methodology

## Purpose

This toolkit reconstructs public Kaspa and KCC20 activity from transactions,
UTXOs, covenant state, and documented public services. It produces
reproducible technical evidence, not identity determinations, legal opinions,
or findings of intent.

## Core rules

1. Preserve raw public responses and record source URL, retrieval time, parser
   version, decompressed-body SHA-256, and any retrieval failure.
2. Normalize transactions before analysis. Represent each spent output by the
   canonical pair `(transaction_id, output_index)` and retain integer sompi
   values. Do not use floating point for chain accounting.
3. Resolve prior outpoints before computing transaction fees, address net flow,
   wallet balances, funding, or proceeds. State when the accessible history is
   incomplete.
4. Treat token/covenant decoding as an observed protocol fact. Preserve raw
   fields and unknown owner or state types; do not convert a protocol label
   into a person or organization.
5. Reconstruct holder, wallet, AMM, and LP ledgers deterministically. Reconcile
   opening balance, credits, uses, protocol outputs, network fees, and closing
   balance where the data permits.
6. Trace funding and proceeds by exact spent outpoints. Record hop limit,
   direction, amounts, fan-in/fan-out allocation method, cycle handling, and
   corpus scope.
7. Stop tracing at a service boundary by default. A service address can show
   interaction with that service; it does not identify a customer or final
   beneficiary.
8. Treat AMM state transitions, fee decomposition, liquidity shares, and
   timing metrics as mechanical analyses. State the protocol profile,
   arithmetic assumptions, rounding, and whether a live state is unresolved.
9. Freeze small public fixtures for regression tests and provide commands to
   rebuild larger datasets. Live endpoints may later differ from frozen
   snapshots.

## Evidence output contract

Every substantive result should include:

- `relationship_type`: what was observed, such as a transfer, common input,
  service interaction, or protocol output;
- `evidence_strength`: one of the classes in
  [evidence-standards.md](evidence-standards.md);
- `source_txids` or frozen-source identifiers;
- exact integer amounts and time bounds where applicable;
- method, assumptions, and known limitations;
- `service_boundary`: whether the result reaches a custodial or pooled service;
- `attribution_warning`: a concise limit on the inference.

Use canonical full addresses in machine-readable evidence. Do not abbreviate
addresses in source data.

## Reproducibility and review

Analyses must be reproducible from public data and versioned code. A passing
test validates the implemented method and fixture; it does not establish
ownership, intent, causation, fraud, coordination, or completeness beyond the
declared evidence scope.

New token studies must define token and covenant identifiers in study-specific
configuration, not generic modules. Studies must document public sources,
cutoff time, methods, results, and limitations. Private correspondence,
screenshots, identities, credentials, and browser/session artifacts are not
inputs to public studies.
