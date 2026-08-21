"""Exact outpoint indexing and spent-outpoint traversal."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Literal

from .services import ServiceRegistry
from .transactions import Outpoint, Transaction, TransactionOutput, deduplicate_transactions


@dataclass(frozen=True)
class CreatedOutput:
    outpoint: Outpoint
    output: TransactionOutput
    accepting_block_time_ms: int | None


@dataclass(frozen=True)
class OutpointTraceStep:
    hop: int
    transaction_id: str
    outpoint: Outpoint
    amount_sompi: int
    address: str | None
    direction: Literal["backward", "forward"]
    stopped_at_service: bool


def output_index(transactions: Iterable[Transaction]) -> dict[Outpoint, CreatedOutput]:
    result: dict[Outpoint, CreatedOutput] = {}
    for transaction in deduplicate_transactions(transactions):
        for output in transaction.outputs:
            outpoint = Outpoint(transaction.transaction_id, output.index)
            if outpoint in result:
                raise ValueError(f"duplicate output {outpoint}")
            result[outpoint] = CreatedOutput(outpoint, output, transaction.accepting_block_time_ms)
    return result


def spending_index(transactions: Iterable[Transaction]) -> dict[Outpoint, Transaction]:
    result: dict[Outpoint, Transaction] = {}
    for transaction in deduplicate_transactions(transactions):
        for item in transaction.inputs:
            prior = result.get(item.previous_outpoint)
            if prior is not None and prior.transaction_id != transaction.transaction_id:
                raise ValueError(f"outpoint {item.previous_outpoint} has multiple captured spends")
            result[item.previous_outpoint] = transaction
    return result


def find_spending_transaction(
    transactions: Iterable[Transaction], outpoint: Outpoint
) -> Transaction | None:
    return spending_index(transactions).get(outpoint)


def unspent_outputs(
    transactions: Iterable[Transaction], *, address: str | None = None
) -> tuple[CreatedOutput, ...]:
    rows = tuple(deduplicate_transactions(transactions))
    created = output_index(rows)
    spent = spending_index(rows)
    return tuple(
        created[outpoint]
        for outpoint in sorted(created)
        if outpoint not in spent
        and (address is None or created[outpoint].output.address == address)
    )


def trace_outpoints(
    transactions: Iterable[Transaction],
    start_outpoints: Iterable[Outpoint],
    *,
    direction: Literal["backward", "forward"],
    max_hops: int,
    services: ServiceRegistry | None = None,
) -> tuple[OutpointTraceStep, ...]:
    """Trace exact spent-outpoint lineage and stop at custodial boundaries.

    Backward traversal follows inputs of the transaction that created each
    frontier output. Forward traversal follows the unique captured spender and
    emits its newly created outputs. This preserves fan-in/fan-out explicitly;
    it does not guess proportional ownership through a transaction.
    """
    if direction not in {"backward", "forward"} or max_hops < 0:
        raise ValueError("invalid direction or hop limit")
    rows = deduplicate_transactions(transactions)
    by_txid = {row.transaction_id: row for row in rows}
    created = output_index(rows)
    spent = spending_index(rows)
    registry = services or ServiceRegistry()
    frontier = tuple(sorted(set(start_outpoints)))
    seen: set[tuple[Outpoint, str]] = set()
    result: list[OutpointTraceStep] = []
    for hop in range(1, max_hops + 1):
        next_frontier: list[Outpoint] = []
        for outpoint in frontier:
            if (outpoint, direction) in seen:
                continue
            seen.add((outpoint, direction))
            if direction == "backward":
                creator = by_txid.get(outpoint.transaction_id)
                if creator is None:
                    continue
                candidates = tuple(item.previous_outpoint for item in creator.inputs)
                txid = creator.transaction_id
            else:
                spender = spent.get(outpoint)
                if spender is None:
                    continue
                candidates = tuple(
                    Outpoint(spender.transaction_id, output.index) for output in spender.outputs
                )
                txid = spender.transaction_id
            for candidate in candidates:
                row = created.get(candidate)
                amount = row.output.amount_sompi if row else 0
                address = row.output.address if row else None
                stopped = bool(address and registry.require_stop(address))
                result.append(
                    OutpointTraceStep(hop, txid, candidate, amount, address, direction, stopped)
                )
                if not stopped:
                    next_frontier.append(candidate)
        frontier = tuple(sorted(set(next_frontier)))
        if not frontier:
            break
    return tuple(result)

