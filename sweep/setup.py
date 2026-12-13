
import typer

from rich.console import Console
from rich.panel import Panel
from rich.prompt import Confirm

from sweep.config.settings import (
    DEFAULT_SETTINGS,
    CONFIG_FILE,
    save_settings,
)


console = Console()


def run_setup():
    console.print(
        Panel(
            "[bold cyan]Welcome to Sweep![/bold cyan]\n"
            "Let's configure your cleanup preferences.",
            border_style="cyan",
        )
    )

    console.print(
        "\n[bold]Choose which categories Sweep should manage.[/bold]"
    )

    settings = DEFAULT_SETTINGS.copy()
    settings["cleaners"] = {}

    categories = {
        "pacman_cache": "Pacman package cache",
        "user_cache": "User cache",
        "system_logs": "System logs",
        "temporary_files": "Temporary files",
        "thumbnails": "Thumbnail cache",
        "browser_cache": "Browser cache",
    }

    defaults = DEFAULT_SETTINGS["cleaners"]

    for key, description in categories.items():
        enabled = Confirm.ask(
            f"{description}?",
            default=defaults[key],
        )

        settings["cleaners"][key] = enabled

    save_settings(settings)

    console.print(
        Panel(
            f"[green]Configuration saved successfully![/green]\n\n"
            f"Location: {CONFIG_FILE}",
            border_style="green",
        )
    )

    console.print(
        "\nYou can change these preferences later using "
        "[cyan]sweep config[/cyan]."
    )
