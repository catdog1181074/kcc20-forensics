# Public fixture

`kaspa_tx_d83b3ac5_normalized.json` is a deliberately reduced subset of the
public Kaspa REST response for transaction
`d83b3ac5c12af6cf27612361d4eb5ef408e61b840e0c3e23716c029a66ecb827`.
It retains only the fields needed for exact transaction-ledger regression.

Source:
`https://api.kaspa.org/transactions/d83b3ac5c12af6cf27612361d4eb5ef408e61b840e0c3e23716c029a66ecb827?resolve_previous_outpoints=light`

The fixture is public-chain data, not a copy of a private capture. Live API
responses may acquire additional fields or presentation changes; the on-chain
transaction itself is immutable.

[`manifest.json`](manifest.json) records the fixture-byte SHA-256, the live
response-byte SHA-256 observed during release validation, the retrieval time,
and the reduction applied. The two hashes intentionally cover different byte
sequences.
