# Kaspa transaction model

The core model normalizes provider dictionaries into immutable `Transaction`,
`TransactionInput`, `TransactionOutput`, and `Outpoint` records.

## Exact accounting

Resolved inputs must provide the prior outpoint, amount in sompi, and—when
available—the prior address. Transaction fee is:

```text
sum(resolved input sompi) - sum(output sompi)
```

A negative result is rejected. Address flow is outputs to the address minus
resolved inputs from it. All quantities remain integers until display.

## Outpoint lineage

Funding ancestry follows the exact inputs of the transaction that created a
frontier output. Proceeds tracing follows the unique captured spender and then
emits each created output separately. Fan-in and fan-out are preserved; the
library does not guess proportional beneficial ownership through a transaction.

“No captured spender” means only that the corpus does not contain a spender.
It is not proof that the output is live unless a current node/indexer check also
confirms that state.

## Completeness

Address histories and transaction corpora carry an external completeness
assumption. Provider pagination, pruning, transient errors, or unresolved prior
outpoints can invalidate a ledger. Callers must record the source, cutoff,
pagination, and reconciliation status.

