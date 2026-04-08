#!/usr/bin/env python3
"""TIE Analyzer CLI — Analyze Time in Engineering for high-TIE incidents."""

import os
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import box

from mock_data import generate_mock_incidents, TEAM_IDS
from analyzer import analyze_all
from report import generate_html_report

console = Console()


def print_summary(analysis: dict):
    """Print a rich summary to the terminal."""
    s = analysis["summary"]

    console.print()
    console.print(Panel.fit(
        f"[bold cyan]TIE Analyzer[/bold cyan]  —  Teams {TEAM_IDS}",
        subtitle="Time in Engineering Report",
    ))
    console.print()

    # Summary cards
    table = Table(box=box.ROUNDED, show_header=False, padding=(0, 2))
    table.add_column("Metric", style="bold")
    table.add_column("Value", justify="right")
    table.add_row("Total Incidents", str(s["total_incidents"]))
    table.add_row("Total TIE", f"[red bold]{s['total_tie_hours']} hrs[/red bold]")
    table.add_row("SWE Time", f"[cyan]{s['total_swe_hours']} hrs ({s['swe_pct']}%)[/cyan]")
    table.add_row("Support Time", f"[yellow]{s['total_support_hours']} hrs ({s['support_pct']}%)[/yellow]")
    console.print(table)
    console.print()

    # Incident table
    inc_table = Table(title="Top 10 High TIE Incidents", box=box.HEAVY_EDGE)
    inc_table.add_column("ID", style="dim")
    inc_table.add_column("Title", max_width=35)
    inc_table.add_column("Sev", justify="center")
    inc_table.add_column("Service")
    inc_table.add_column("Status")
    inc_table.add_column("TIE (hrs)", justify="right", style="red bold")
    inc_table.add_column("SWE (hrs)", justify="right", style="cyan")
    inc_table.add_column("Support (hrs)", justify="right", style="yellow")

    sev_colors = {1: "red bold", 2: "yellow", 3: "dim"}
    status_colors = {"Active": "red", "Mitigated": "yellow", "Resolved": "green"}

    for inc in analysis["incidents"]:
        sev_style = sev_colors.get(inc["severity"], "")
        status_style = status_colors.get(inc["status"], "")
        inc_table.add_row(
            str(inc["incident_id"]),
            inc["title"],
            f"[{sev_style}]Sev {inc['severity']}[/{sev_style}]",
            inc["service"],
            f"[{status_style}]{inc['status']}[/{status_style}]",
            str(inc["total_tie_hours"]),
            str(inc["swe_hours"]),
            str(inc["support_hours"]),
        )

    console.print(inc_table)
    console.print()


def main():
    console.print("[dim]Fetching top 10 high TIE incidents (mock data)...[/dim]")
    incidents = generate_mock_incidents(count=10)

    console.print("[dim]Analyzing discussion entries (skipping CN= and gaustav)...[/dim]")
    analysis = analyze_all(incidents)

    print_summary(analysis)

    report_path = os.path.join(os.path.dirname(__file__), "tie_report.html")
    generate_html_report(analysis, TEAM_IDS, report_path)
    console.print(f"[green bold]✓[/green bold] HTML report saved to [underline]{report_path}[/underline]")
    console.print()


if __name__ == "__main__":
    main()
