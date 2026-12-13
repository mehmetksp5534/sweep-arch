
from pathlib import Path

import yaml


CONFIG_DIR = Path.home() / ".config" / "sweep"
CONFIG_FILE = CONFIG_DIR / "config.yaml"

DEFAULT_SETTINGS = {
    "version": 1,
    "cleaners": {
        "pacman_cache": True,
        "user_cache": True,
        "system_logs": True,
        "temporary_files": True,
        "thumbnails": True,
        "browser_cache": False,
    },
}


def load_settings() -> dict:
    """Load settings or return default settings."""
    if not CONFIG_FILE.exists():
        return DEFAULT_SETTINGS.copy()

    try:
        with CONFIG_FILE.open("r", encoding="utf-8") as file:
            settings = yaml.safe_load(file)

        if not isinstance(settings, dict):
            return DEFAULT_SETTINGS.copy()

        return settings

    except (OSError, yaml.YAMLError):
        return DEFAULT_SETTINGS.copy()


def save_settings(settings: dict) -> None:
    """Save settings to the user's configuration directory."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    with CONFIG_FILE.open("w", encoding="utf-8") as file:
        yaml.safe_dump(
            settings,
            file,
            sort_keys=False,
            allow_unicode=True,
        )


def update_setting(key: str, value: bool) -> None:
    """Update a single cleaner preference."""
    settings = load_settings()

    if "cleaners" not in settings:
        settings["cleaners"] = DEFAULT_SETTINGS["cleaners"].copy()

    if key not in DEFAULT_SETTINGS["cleaners"]:
        raise ValueError(f"Unknown setting: {key}")

    settings["cleaners"][key] = value
    save_settings(settings)
