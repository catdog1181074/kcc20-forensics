"""Small CLI over the validated lower-level APIs."""

from __future__ import annotations

from dataclasses import asdict
import json
from pathlib import Path
from typing import Annotated

import typer

from .amm import FeeSchedule, quote_exact_input
from .clustering import common_input_evidence
from .covenant import decode_pool_state, order_state_chain, transition_type
from .evidence import EvidenceClass
from .graph import EvidenceGraph, GraphEdge, GraphNode, write_csv, write_json
from .holders import HolderBalance, concentration
from .io import read_json
from .kaspa import KaspaClient
from .lp import remove_liquidity
from .markets import mechanical_token_sale
from .screening import OrderedTrade, detect_brackets, permutation_bracket_counts
from .services import ServiceBoundary, ServiceKind, ServiceRegistry
from .tracing import trace_addresses
from .transactions import normalize_transaction, sompi_to_kas
from .wallets import resolve_signed_trade_wallet

app = typer.Typer(no_args_is_help=True, help="Evidence-bounded Kaspa/KCC20 forensic tools")


def _transaction_summary(row, address: str | None = None) -> dict:
    summary = {
        "transaction_id": row.transaction_id,
        "accepting_block_time_ms": row.accepting_block_time_ms,
        "input_sompi": row.input_sompi,
        "output_sompi": row.output_sompi,
        "fee_sompi": row.fee_sompi,
        "fee_kas": sompi_to_kas(row.fee_sompi),
        "input_addresses": row.input_addresses,
        "output_addresses": row.output_addresses,
    }
    if address is not None:
        net_sompi = row.address_net_sompi(address)
        summary["address"] = address
        summary["address_net_sompi"] = net_sompi
        summary["address_net_kas"] = sompi_to_kas(net_sompi)
    return summary


def _transactions(path: Path):
    payload = read_json(path)
    rows = payload if isinstance(payload, list) else payload.get("transactions", [])
    return tuple(normalize_transaction(row) for row in rows)


@app.command("address-history")
def address_history(
    address: str,
    output: Annotated[Path | None, typer.Option(help="Optional JSON output path")] = None,
    limit: int = 500,
) -> None:
    """Fetch a public address-history page with resolved previous outpoints."""
    payload = KaspaClient().address_history(address, limit=limit)
    text = json.dumps(payload, indent=2, sort_keys=True) + "\n"
    if output:
        output.write_text(text, encoding="utf-8")
    else:
        typer.echo(text, nl=False)


def _trace(corpus: Path, address: str, direction: str, max_hops: int) -> None:
    steps = trace_addresses(_transactions(corpus), [address], direction=direction, max_hops=max_hops)
    typer.echo(json.dumps([asdict(row) for row in steps], indent=2, sort_keys=True))


@app.command("trace-funding")
def trace_funding(corpus: Path, address: str, max_hops: int = 3) -> None:
    """Trace captured funding ancestry; custodial labels should be supplied in Python APIs."""
    _trace(corpus, address, "backward", max_hops)


@app.command("trace-proceeds")
def trace_proceeds(corpus: Path, address: str, max_hops: int = 3) -> None:
    """Trace captured forward proceeds without inferring beneficiary identity."""
    _trace(corpus, address, "forward", max_hops)


@app.command("common-inputs")
def common_inputs(corpus: Path, subject_address: str, comparison_address: str) -> None:
    rows = common_input_evidence(_transactions(corpus), subject_address, comparison_address)
    typer.echo(json.dumps([asdict(row) for row in rows], indent=2, sort_keys=True))


@app.command("holders")
def holders(snapshot: Path, top_n: int = 10) -> None:
    rows = [HolderBalance(str(row["address"]), int(row["balance"])) for row in read_json(snapshot)]
    typer.echo(json.dumps({"top_n": top_n, "concentration": str(concentration(rows, top_n=top_n))}))


@app.command("amm-history")
def amm_history(states: Path) -> None:
    """Decode and order a captured public pool-state archive."""
    rows = read_json(states)
    ordered = order_state_chain(decode_pool_state(row) for row in rows)
    result = []
    for index, state in enumerate(ordered):
        result.append({
            **asdict(state),
            "transition_from_previous": (
                transition_type(ordered[index - 1], state) if index else None
            ),
        })
    typer.echo(json.dumps(result, indent=2, sort_keys=True))


@app.command("amm-quote")
def amm_quote(
    reserve_in: int,
    reserve_out: int,
    amount_in: int,
    protocol_bps: int = 0,
    creator_bps: int = 0,
    retained_lp_bps: int = 0,
) -> None:
    quote = quote_exact_input(
        reserve_in,
        reserve_out,
        amount_in,
        FeeSchedule(protocol_bps, creator_bps, retained_lp_bps),
    )
    typer.echo(json.dumps(asdict(quote), sort_keys=True))


@app.command("lp-remove")
def lp_remove(
    kas_sompi: int, token: int, total_shares: int, shares: int, locked_shares: int = 0
) -> None:
    typer.echo(
        json.dumps(
            asdict(
                remove_liquidity(
                    kas_sompi, token, total_shares, shares, locked_shares=locked_shares
                )
            ),
            sort_keys=True,
        )
    )


@app.command("lp-history")
def lp_history(events: Path) -> None:
    """Replay declared LP removals using exact integer floor arithmetic."""
    payload = read_json(events)
    kas_sompi = int(payload["opening_kas_sompi"])
    token = int(payload["opening_token"])
    total_shares = int(payload["opening_total_shares"])
    locked_shares = int(payload.get("locked_shares", 0))
    result = []
    for event in payload["removals"]:
        removal = remove_liquidity(
            kas_sompi,
            token,
            total_shares,
            int(event["shares"]),
            locked_shares=locked_shares,
        )
        result.append({"transaction_id": event.get("transaction_id"), **asdict(removal)})
        kas_sompi, token, total_shares = (
            removal.kas_sompi_after,
            removal.token_after,
            removal.shares_after,
        )
    typer.echo(json.dumps(result, indent=2, sort_keys=True))


@app.command("recurring-trader")
def recurring_trader(corpus: Path, trades: Path) -> None:
    """Resolve signed-flow addresses for a declared sequence of trade txids."""
    by_txid = {row.transaction_id: row for row in _transactions(corpus)}
    result = []
    for event in read_json(trades):
        txid = str(event["transaction_id"])
        resolution = resolve_signed_trade_wallet(by_txid[txid], str(event["side"]))
        result.append({"transaction_id": txid, "side": event["side"], **asdict(resolution)})
    typer.echo(json.dumps(result, indent=2, sort_keys=True))


@app.command("mev-screen")
def mev_screen(trades: Path, permutations: int = 1000, seed: int = 0) -> None:
    """Screen declared state-ordered trades for structural brackets."""
    rows = tuple(OrderedTrade(**row) for row in read_json(trades))
    candidates = detect_brackets(rows)
    controls = permutation_bracket_counts(rows, iterations=permutations, seed=seed)
    typer.echo(json.dumps({
        "candidates": [asdict(row) for row in candidates],
        "candidate_count": len(candidates),
        "permutation_iterations": permutations,
        "permutation_seed": seed,
        "permutation_mean_count": sum(controls) / len(controls),
        "limitation": "Structural candidates are not findings of MEV, coordination, intent, or identity.",
    }, indent=2, sort_keys=True))


@app.command("market-impact")
def market_impact(
    kas_reserve_sompi: int,
    token_reserve: int,
    token_in: int,
    protocol_bps: int = 0,
    creator_bps: int = 0,
    retained_lp_bps: int = 0,
) -> None:
    """Calculate a mechanical constant-product token-sale scenario."""
    result = mechanical_token_sale(
        kas_reserve_sompi,
        token_reserve,
        token_in,
        FeeSchedule(protocol_bps, creator_bps, retained_lp_bps),
    )
    typer.echo(json.dumps({key: str(value) for key, value in result.items()}, indent=2, sort_keys=True))


@app.command("graph")
def graph(specification: Path, output: Path, csv_output: bool = False) -> None:
    """Validate and export the evidence-aware graph interchange schema."""
    payload = read_json(specification)
    nodes = tuple(GraphNode(**row) for row in payload["nodes"])
    edges = tuple(
        GraphEdge(**{**row, "evidence_strength": EvidenceClass(row["evidence_strength"])})
        for row in payload["edges"]
    )
    result = EvidenceGraph(nodes, edges)
    if csv_output:
        write_csv(result, output)
    else:
        write_json(result, output)


@app.command("service-boundaries")
def service_boundaries(registry: Path, address: str) -> None:
    rows = [
        ServiceBoundary(
            address=str(row["address"]),
            service_name=str(row["service_name"]),
            kind=ServiceKind(row["kind"]),
            source=str(row["source"]),
            confidence=str(row.get("confidence", "public_label")),
        )
        for row in read_json(registry)
    ]
    match = ServiceRegistry(rows).get(address)
    typer.echo(json.dumps(asdict(match) if match else None, sort_keys=True))


@app.command("transaction")
def transaction(transaction_id: str) -> None:
    """Fetch and summarize one public transaction."""
    row = KaspaClient().transaction(transaction_id)
    typer.echo(json.dumps(_transaction_summary(row), indent=2, sort_keys=True))


@app.command("transaction-file")
def transaction_file(
    fixture: Path,
    address: Annotated[
        str | None,
        typer.Option(help="Optional address whose signed net KAS flow is reported"),
    ] = None,
) -> None:
    """Reproduce exact transaction accounting from a frozen public fixture."""
    row = normalize_transaction(read_json(fixture))
    typer.echo(json.dumps(_transaction_summary(row, address), indent=2, sort_keys=True))


if __name__ == "__main__":
    app()
