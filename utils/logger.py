"""
🎨 LatAm Truth Oracle — Rich Logger
Premium console output with Rich formatting.
"""

import time
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.text import Text
from rich import box

console = Console()


def print_banner():
    """Display the project banner."""
    banner = Text()
    banner.append("🏛️ ", style="bold")
    banner.append("LatAm Truth Oracle", style="bold magenta")
    banner.append(" — ", style="dim")
    banner.append("Bittensor Subnet", style="bold cyan")

    panel = Panel(
        banner,
        subtitle="[dim]Verifiable Real-World Price Data[/dim]",
        border_style="bright_magenta",
        box=box.DOUBLE_EDGE,
        padding=(1, 4),
    )
    console.print(panel)
    console.print()


def print_phase(phase: str, description: str = ""):
    """Print a phase header."""
    emoji_map = {
        "commit": "🔒",
        "reveal": "🔓",
        "score": "🏆",
        "weight": "⚖️",
        "challenge": "🎯",
        "timeout": "⏳",
    }
    emoji = emoji_map.get(phase.lower(), "📌")
    console.rule(f"[bold cyan]{emoji} Phase: {phase}[/bold cyan]")
    if description:
        console.print(f"  [dim]{description}[/dim]")
    console.print()


def print_miner_response(uid: int, status: str, details: str = ""):
    """Print a colored miner response."""
    colors = {
        "commit": "green",
        "reveal": "blue",
        "timeout": "red",
        "error": "red",
        "verified": "bright_green",
        "failed": "bright_red",
    }
    color = colors.get(status.lower(), "white")
    console.print(f"  [{color}]⛏️  UID {uid}[/{color}] → [{color}]{status}[/{color}] {details}")


def print_score_summary(total_miners: int, valid: int, invalid: int):
    """Print scoring summary."""
    console.print()
    table = Table(title="📊 Round Summary", box=box.ROUNDED, show_lines=True)
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="bold white", justify="center")
    table.add_row("Total Miners", str(total_miners))
    table.add_row("✅ Valid Responses", f"[green]{valid}[/green]")
    table.add_row("❌ Invalid/Timeout", f"[red]{invalid}[/red]")
    console.print(table)
    console.print()


def create_countdown(seconds: int, label: str = "Commit-Reveal Timeout"):
    """Create a progress bar countdown."""
    with Progress(
        SpinnerColumn(),
        TextColumn(f"[bold cyan]{label}"),
        BarColumn(bar_width=40),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console,
    ) as progress:
        task = progress.add_task(label, total=seconds)
        for _ in range(seconds):
            time.sleep(1)
            progress.advance(task, 1)


def print_weights_set(netuid: int, uids: list, weights: list):
    """Print weight setting confirmation."""
    console.print()
    panel_content = Text()
    panel_content.append(f"NetUID: {netuid}\n", style="cyan")
    for uid, w in zip(uids, weights):
        bar = "█" * int(w * 20)
        panel_content.append(f"  UID {uid}: ", style="white")
        panel_content.append(f"{bar} ", style="green")
        panel_content.append(f"{w:.4f}\n", style="bold")

    console.print(Panel(
        panel_content,
        title="[bold green]⚖️ Weights Set On-Chain[/bold green]",
        border_style="green",
        box=box.ROUNDED,
    ))
