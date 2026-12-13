
from pathlib import Path


def get_os_release() -> dict[str, str]:
    """Read Linux distribution information from /etc/os-release."""
    release_file = Path("/etc/os-release")

    if not release_file.exists():
        return {}

    data = {}

    for line in release_file.read_text(encoding="utf-8").splitlines():
        if "=" not in line or line.startswith("#"):
            continue

        key, value = line.split("=", 1)
        data[key] = value.strip().strip('"').strip("'")

    return data


def get_system_info() -> dict[str, str | bool]:
    """Return basic information about the current Linux distribution."""
    release = get_os_release()

    distro_id = release.get("ID", "unknown").lower()
    id_like = release.get("ID_LIKE", "").lower().split()

    arch_distributions = {
        "arch",
        "cachyos",
        "manjaro",
        "endeavouros",
        "garuda",
        "artix",
        "arcolinux",
        "archcraft",
    }

    is_arch_based = (
        distro_id in arch_distributions
        or "arch" in id_like
    )

    return {
        "name": release.get("PRETTY_NAME", "Unknown Linux"),
        "id": distro_id,
        "version": release.get("VERSION_ID", "Unknown"),
        "is_arch_based": is_arch_based,
    }
