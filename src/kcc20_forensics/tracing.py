"""Deterministic address and outpoint tracing with service-boundary stops."""

from __future__ import annotations

from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Iterable, Literal

from .services import ServiceRegistry
from .transactions import Transaction, deduplicate_transactions


@dataclass(frozen=True)
class TraceStep:
    hop: int
    transaction_id: str
    timestamp_ms: int | None
    frontier_address: str
    discovered_addresses: tuple[str, ...]
    direction: Literal["backward", "forward"]
    stopped_at_service: bool = False


def trace_addresses(
    transactions: Iterable[Transaction],
    start_addresses: Iterable[str],
    *,
    direction: Literal["backward", "forward"],
    max_hops: int,
    services: ServiceRegistry | None = None,
) -> tuple[TraceStep, ...]:
    if max_hops < 0:
        raise ValueError("max_hops must be nonnegative")
    if direction not in {"backward", "forward"}:
        raise ValueError("direction must be backward or forward")
    registry = services or ServiceRegistry()
    corpus = deduplicate_transactions(transactions)
    index: dict[str, list[Transaction]] = defaultdict(list)
    for transaction in corpus:
        frontier = transaction.output_addresses if direction == "backward" else transaction.input_addresses
        for address in frontier:
            index[address].append(transaction)

    initial = sorted(set(start_addresses))
    queue = deque((address, 0) for address in initial)
    best_depth = {address: 0 for address in initial}
    seen_transactions: set[str] = set()
    result: list[TraceStep] = []
    while queue:
        address, depth = queue.popleft()
        if depth >= max_hops:
            continue
        for transaction in index.get(address, []):
            discovered = (
                transaction.input_addresses if direction == "backward" else transaction.output_addresses
            )
            next_depth = depth + 1
            stopped = any(registry.require_stop(item) for item in discovered)
            if transaction.transaction_id not in seen_transactions:
                seen_transactions.add(transaction.transaction_id)
                result.append(
                    TraceStep(
                        next_depth,
                        transaction.transaction_id,
                        transaction.accepting_block_time_ms,
                        address,
                        discovered,
                        direction,
                        stopped,
                    )
                )
            for item in discovered:
                if registry.require_stop(item):
                    continue
                if best_depth.get(item, max_hops + 1) > next_depth:
                    best_depth[item] = next_depth
                    queue.append((item, next_depth))
    return tuple(
        sorted(
            result,
            key=lambda row: (row.hop, row.timestamp_ms or 0, row.transaction_id, row.frontier_address),
        )
    )


def convergence_addresses(left: Iterable[TraceStep], right: Iterable[TraceStep]) -> tuple[str, ...]:
    left_addresses = {address for step in left for address in step.discovered_addresses}
    right_addresses = {address for step in right for address in step.discovered_addresses}
    return tuple(sorted(left_addresses & right_addresses))

