
import shutil
import subprocess


def scan_pacman_cache() -> dict:
    """Inspect Pacman cache candidates without deleting anything."""

    paccache = shutil.which("paccache")

    if paccache is None:
        return {
            "status": "unavailable",
            "message": "paccache is not installed.",
            "output": "",
        }

    try:
        result = subprocess.run(
            [paccache, "--dryrun", "--verbose"],
            capture_output=True,
            text=True,
            check=False,
            timeout=30,
        )

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "paccache timed out.",
            "output": "",
        }

    except OSError as error:
        return {
            "status": "error",
            "message": str(error),
            "output": "",
        }

    output = (result.stdout + result.stderr).strip()

    if result.returncode != 0:
        return {
            "status": "error",
            "message": "paccache returned an error.",
            "output": output,
        }

    if "no candidate packages found for pruning" in output.lower():
        return {
            "status": "completed",
            "message": "No candidate packages found.",
            "output": output,
        }

    return {
        "status": "completed",
        "message": "Cache scan completed.",
        "output": output,
    }
