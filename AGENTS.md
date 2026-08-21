# Agent guide

This file is authoritative for AI-assisted work in this repository.

## Architecture

- `src/kcc20_forensics/transactions.py`, `utxo.py`, `wallets.py`: exact
  transaction/outpoint/ledger core.
- `kcc20.py`, `covenant.py`: token and covenant state.
- `tracing.py`, `clustering.py`, `services.py`, `evidence.py`: relationship
  evidence and attribution boundaries.
- `amm.py`, `lp.py`, `markets.py`, `holders.py`, `timing.py`, `screening.py`:
  market and behavioral analysis.
- `graph.py`: evidence-aware interchange format.
- `capture.py`, `io.py`, `kaspa.py`: reproducible public evidence retrieval.
- `studies/`: token-specific questions; generic modules must not import them.

## Non-negotiable evidence rules

1. Return evidence facts, classifications, txids, and limitations. Do not make
   identity or common-control declarations automatically.
2. Stop attribution at custodial/service boundaries by default.
3. Treat protocol-controlled outputs as `PROTOCOL_ONLY`, not direct transfers.
4. Attribute trades from resolved signed flows, never frontend adjacency.
5. Keep sompi and token units as integers; use Decimal or exact strings at
   presentation boundaries.
6. Preserve full canonical addresses in substantive machine-readable data.
7. Similar timing, amount, or strategy is `BEHAVIORAL` evidence only.

## Tests required for changes

Add adversarial and regression coverage for every parser, formula, trace rule,
or schema change. Required themes include malformed input, unresolved previous
outpoints, multiple-spend conflicts, fan-in/fan-out, service stops, protocol
exclusion, integer rounding, locked-share floors, unknown basis, and graph
warning enforcement. Run `pytest` and the release privacy scans.

## Adding a token study

1. Define a neutral question and analysis cutoff.
2. Record only public source URLs/txids and a protocol-version profile.
3. Freeze the smallest reviewed fixture needed for deterministic tests.
4. Hash the exact decompressed fixture bytes.
5. Separate facts, derived mechanics, counterfactuals, attribution, and
   limitations.
6. Provide a reproduction command that does not depend on private data.

Never add private screenshots, correspondence, local paths, credentials,
browser artifacts, complete private research logs, or source-repository history.

