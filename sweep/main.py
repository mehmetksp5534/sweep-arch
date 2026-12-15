
import typer

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.progress import track
from rich.prompt import Confirm

from sweep import __version__
from sweep.setup import run_setup
from sweep.utils.system import get_system_info
from sweep.config.settings import load_settings, update_setting
from sweep.scanner import scan_category, format_size
from sweep.cleaners.planner import create_cleanup_plan


app = typer.Typer(
    name="sweep",
    help="A modular cleanup utility for Arch-based Linux distributions.",
    no_args_is_help=False,
    invoke_without_command=True,
)

console = Console()


CATEGORIES = {
    "pacman_cache": "Pacman package cache",
    "user_cache": "User cache",
    "system_logs": "System logs",
    "temporary_files": "Temporary files",
    "thumbnails": "Thumbnail cache",
    "browser_cache": "Browser cache",
}

STATUS_LABELS = {
    "completed": "[green]Completed[/green]",
    "partial": "[yellow]Partial[/yellow]",
    "failed": "[red]Failed[/red]",
}


def version_callback(value: bool):
    if value:
        console.print(f"Sweep {__version__}")
        raise typer.Exit()


@app.callback()
def main(
    ctx: typer.Context,
    version: bool = typer.Option(
        False,
        "--version",
        "-v",
        callback=version_callback,
        is_eager=True,
    ),
):
    if ctx.invoked_subcommand is None:
        show_status()


@app.command()
def setup():
    """Configure Sweep for the first time."""
    run_setup()


@app.command()
def info():
    """Display system information."""
    show_status()


@app.command()
def config():
    """View and modify cleanup preferences."""

    settings = load_settings()
    cleaners = settings.get("cleaners", {})

    console.print("\n[bold cyan]Sweep Configuration[/bold cyan]\n")

    for key, description in CATEGORIES.items():
        enabled = cleaners.get(key, False)

        status = (
            "[green]Enabled[/green]"
            if enabled
            else "[red]Disabled[/red]"
        )

        console.print(f"{description}: {status}")

    if not Confirm.ask(
        "\nWould you like to modify settings?",
        default=False,
    ):
        return

    for key, description in CATEGORIES.items():
        current = cleaners.get(key, False)

        new_value = Confirm.ask(
            f"Enable {description}?",
            default=current,
        )

        update_setting(key, new_value)

    console.print("\n[green]Settings updated successfully![/green]")


@app.command()
def scan():
    """Scan enabled cleanup categories without modifying files."""

    settings = load_settings()
    cleaners = settings.get("cleaners", {})

    console.print(
        Panel(
            "[bold cyan]Sweep Scanner[/bold cyan]\n"
            "Analyzing selected cleanup categories...",
            border_style="cyan",
        )
    )

    enabled_categories = [
        (key, name)
        for key, name in CATEGORIES.items()
        if cleaners.get(key, False)
    ]

    if not enabled_categories:
        console.print("[yellow]No categories are enabled.[/yellow]")
        return

    results = []

    total_size = 0
    total_files = 0
    total_errors = 0
    total_skipped = 0

    for key, name in track(
        enabled_categories,
        description="Scanning...",
    ):
        result = scan_category(key)

        results.append((name, result))

        total_size += result["size"]
        total_files += result["files"]
        total_errors += result["errors"]
        total_skipped += result["skipped"]

    table = Table(title="Scan Results")

    table.add_column("Category", style="cyan")
    table.add_column("Files", justify="right")
    table.add_column("Size", justify="right")
    table.add_column("Skipped", justify="right")
    table.add_column("Status", justify="center")

    for name, result in results:
        status = result.get("status", "failed")

        table.add_row(
            name,
            str(result["files"]),
            format_size(result["size"]),
            str(result["skipped"]),
            STATUS_LABELS.get(status, "[red]Unknown[/red]"),
        )

    table.add_section()

    table.add_row(
        "[bold]Total[/bold]",
        f"[bold]{total_files}[/bold]",
        f"[bold green]{format_size(total_size)}[/bold green]",
        f"[bold]{total_skipped}[/bold]",
        "",
    )

    console.print(table)

    if total_errors:
        console.print(
            f"\n[yellow]Warning: {total_errors} filesystem errors "
            f"occurred. {total_skipped} entries were skipped.[/yellow]"
        )

        console.print("\n[bold yellow]Error Details[/bold yellow]")

        for name, result in results:
            if not result["error_details"]:
                continue

            console.print(f"\n[cyan]{name}[/cyan]")

            for error in result["error_details"]:
                error_type = error.get("type", "filesystem_error")

                console.print(
                    f"  [{error_type}] {error['path']}: {error['error']}",
                    markup=False,
                )

    statuses = [
        result.get("status", "failed")
        for _, result in results
    ]

    if all(status == "failed" for status in statuses):
        overall_status = "failed"
    elif any(status in ("partial", "failed") for status in statuses):
        overall_status = "partial"
    else:
        overall_status = "completed"

    console.print(
        f"\nOverall status: {STATUS_LABELS[overall_status]}"
    )

    console.print(
        "\n[dim]Scanned size is not necessarily reclaimable space.[/dim]"
    )

    console.print(
        "[green]Scan finished.[/green] "
        "No files were modified or deleted."
    )



@app.command()
def plan():
    """Display a proposed cleanup plan without deleting files."""

    cleanup_plan = create_cleanup_plan()

    console.print(
        Panel(
            "[bold cyan]Sweep Cleanup Planner[/bold cyan]\n"
            "Review potential cleanup candidates.",
            border_style="cyan",
        )
    )

    if not cleanup_plan:
        console.print("[yellow]No cleanup candidates found.[/yellow]")
        return

    table = Table(title="Cleanup Plan")

    table.add_column("Category", style="cyan")
    table.add_column("Path", style="dim")
    table.add_column("Files", justify="right")
    table.add_column("Size", justify="right")
    table.add_column("Risk", justify="center")

    total_size = 0
    total_files = 0

    for item in cleanup_plan:
        total_size += item["size"]
        total_files += item["files"]

        risk = item["risk"].capitalize()

        table.add_row(
            item["description"],
            item["path"],
            str(item["files"]),
            format_size(item["size"]),
            risk,
        )

    table.add_section()

    table.add_row(
        "[bold]Total[/bold]",
        "",
        f"[bold]{total_files}[/bold]",
        f"[bold green]{format_size(total_size)}[/bold green]",
        "",
    )

    console.print(table)

    console.print("\n[bold cyan]Cleanup Reasons[/bold cyan]")

    for item in cleanup_plan:
        console.print(
            f"\n[cyan]{item['description']}[/cyan]"
        )
        console.print(f"  Path: {item['path']}")
        console.print(f"  Reason: {item['reason']}")
        console.print(f"  Risk: {item['risk'].capitalize()}")

    console.print(
        "\n[dim]This is an estimate, not guaranteed reclaimable space.[/dim]"
    )

    console.print(
        "[green]No files have been modified or deleted.[/green]"
    )


def show_status():
    system = get_system_info()

    console.print(
        Panel(
            f"[bold cyan]Sweep[/bold cyan] [dim]v{__version__}[/dim]\n"
            "Clean your system. Reclaim your space. Stay in control.",
            border_style="cyan",
        )
    )

    table = Table(title="System Information")

    table.add_column("Property", style="cyan")
    table.add_column("Value")

    table.add_row("Distribution", str(system["name"]))
    table.add_row("Distribution ID", str(system["id"]))
    table.add_row("Version", str(system["version"]))

    status = (
        "[green]Supported[/green]"
        if system["is_arch_based"]
        else "[yellow]Not supported yet[/yellow]"
    )

    table.add_row("Arch compatibility", status)

    console.print(table)
    console.print("\n[dim]No files have been modified or deleted.[/dim]")


if __name__ == "__main__":
    app()
