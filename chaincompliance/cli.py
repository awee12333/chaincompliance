import click, asyncio
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from .pipeline import CompliancePipeline

console = Console()

@click.group()
def cli():
    """ChainCompliance — Real-time regulatory compliance for the on-chain economy."""
    pass

@cli.command()
@click.argument("tx_hash")
def check(tx_hash: str):
    """Check a transaction for compliance."""
    console.print(Panel(f"[bold red]ChainCompliance[/] — Checking {tx_hash[:20]}..."))
    pipeline = CompliancePipeline()
    report = asyncio.run(pipeline.check_transaction(tx_hash))
    color_map = {"critical":"red","high":"yellow","medium":"cyan","low":"green","clean":"dim"}
    c = color_map.get(report.risk_level, "white")
    console.print(f"\n[bold]Target:[/] {report.target[:20]}...")
    console.print(f"[bold]Risk:[/] [{c}]{report.risk_level.upper()}[/]")
    console.print(f"[bold]Checks:[/] {len(report.checks)}")
    console.print(f"[bold]Jurisdictions:[/] {', '.join(report.jurisdictions_affected) or 'None'}")
    if report.flags:
        console.print("[bold]Flags:[/]")
        for f in report.flags: console.print(f"  ⚠️  {f}")

@cli.command()
@click.argument("address")
def wallet(address: str):
    """Check a wallet for compliance."""
    console.print(Panel(f"[bold red]ChainCompliance[/] — Wallet scan: {address[:16]}..."))
    pipeline = CompliancePipeline()
    report = asyncio.run(pipeline.check_wallet(address))
    console.print(f"Risk: {report.risk_level.upper()} | Checks: {len(report.checks)} | Flags: {len(report.flags)}")

@cli.command()
def status():
    """System status."""
    from .config import MIMO_API_KEY
    from .db import get_db
    console.print(Panel("[bold red]ChainCompliance Status[/]"))
    console.print(f"  API Key: {'✅' if MIMO_API_KEY else '❌'}")
    conn = get_db()
    rows = conn.execute("SELECT COUNT(*) as c FROM reports").fetchone()
    console.print(f"  Reports: {rows['c']}")
