# kcc20-forensics

`kcc20-forensics` is a reusable, evidence-bounded toolkit for public Kaspa
transaction, covenant, KCC20 token, market, and relationship analysis. It was
built from methods validated during a KRON investigation, but KRON is presented
only as a collection of case studies—not as the package's organizing premise.

The project is designed for researchers, wallet explorers, market analysts,
and developers building BubbleMaps-like tools who need exact arithmetic and
clear limits on what on-chain relationships can establish.

## Capabilities

- normalized Kaspa transactions with resolved previous outpoints;
- exact sompi/KAS ledgers and deterministic UTXO indexes;
- KCC20 token-state and linked covenant-state decoding;
- backward funding and forward proceeds tracing with custodial stop rules;
- evidence-returning common-input and direct-transfer tests;
- holder concentration, turnover, and supply-overhang metrics;
- constant-product AMM, fee-routing, price-impact, and LP-share arithmetic;
- timing, fixed-target, and structural order screens;
- JSON/CSV graph export with attribution warnings on every weak edge.

## Quick start

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[test]'
pytest
kcc20-forensics --help
```

Example exact transaction summary:

```bash
kcc20-forensics transaction \
  d83b3ac5c12af6cf27612361d4eb5ef408e61b840e0c3e23716c029a66ecb827
```

Example offline graph validation/export:

```bash
kcc20-forensics graph examples/bubblemaps/example_graph.json validated-graph.json
```

See [`docs/methodology.md`](docs/methodology.md),
[`docs/evidence-standards.md`](docs/evidence-standards.md), and the
[`examples/bubblemaps`](examples/bubblemaps) example before interpreting a
relationship graph.

## Evidence philosophy

The toolkit returns technical facts and classified evidence. It does not
automatically declare that addresses share an owner. In particular, a shared
exchange, consolidator, swap endpoint, protocol output, trade size, or cadence
is not identity evidence. Public tracing stops at custodial boundaries because
on-chain data cannot map a service deposit to a later customer withdrawal.

## Case studies

The [`studies/kron`](studies/kron) collection demonstrates the toolkit with
bounded public-chain questions: holder analysis, recurring-trader attribution,
service boundaries, AMM fee routing, LP economics, structural ordering screens,
and whale-sale impact. Each study distinguishes observed facts, modeled
counterfactuals, attribution limits, and reproduction status.

## Limitations

- An accessible address history may be incomplete because of provider limits.
- A decoded covenant schema applies only to the protocol version it describes.
- Service labels can be stale or wrong and need source/capture metadata.
- State-chain order is not necessarily mempool arrival order.
- Mechanical AMM stress is not a forecast or a statement about intent.
- Separate addresses do not prove separate natural persons; an absent link does
  not prove independence.
- Live APIs can change presentation after a fixture is frozen.

## Development

This project was developed with substantial assistance from OpenAI Codex.
Research questions, forensic methodology, interpretation, and validation were
human-directed. Analyses are designed to be independently reproducible from
public blockchain data.

## License

Newly authored code and documentation are licensed under Apache-2.0. Public
blockchain data and third-party services retain their own applicable terms; see
[`NOTICE`](NOTICE) and the validated
[`dependency license audit`](docs/dependency-licenses.md).
