
import os
import stat
from pathlib import Path


HOME = Path.home()

BROWSER_CACHE_PATHS = [
    HOME / ".cache/mozilla/firefox",
    HOME / ".cache/chromium",
    HOME / ".cache/google-chrome",
    HOME / ".cache/microsoft-edge",
    HOME / ".cache/BraveSoftware/Brave-Browser",
    HOME / ".cache/opera",
]

EXCLUDED_CACHE_DIRS = {
    "thumbnails",
    "mozilla",
    "chromium",
    "google-chrome",
    "microsoft-edge",
    "BraveSoftware",
    "opera",
}

MAX_ERROR_DETAILS = 10



def create_result() -> dict:
    return {
        "size": 0,
        "files": 0,
        "errors": 0,
        "skipped": 0,
        "error_details": [],
        "status": "completed",
    }




def add_error(result: dict, path: Path, error: OSError) -> None:
    result["errors"] += 1
    result["skipped"] += 1
    result["status"] = "partial"

    if len(result["error_details"]) < MAX_ERROR_DETAILS:
        result["error_details"].append({
            "path": str(path),
            "error": str(error),
            "type": (
                "permission_denied"
                if isinstance(error, PermissionError)
                else "filesystem_error"
            ),
        })




def merge_results(target: dict, source: dict) -> None:
    target["size"] += source["size"]
    target["files"] += source["files"]
    target["errors"] += source["errors"]
    target["skipped"] += source["skipped"]

    if source["status"] == "failed":
        target["status"] = "failed"
    elif source["status"] == "partial" and target["status"] != "failed":
        target["status"] = "partial"

    remaining = MAX_ERROR_DETAILS - len(target["error_details"])

    if remaining > 0:
        target["error_details"].extend(
            source["error_details"][:remaining]
        )




def get_directory_size(path: Path) -> dict:
    """Calculate directory size without following symbolic links."""

    result = create_result()
    visited_inodes = set()

    try:
        root_stat = path.lstat()
    except FileNotFoundError:
        result["status"] = "missing"
        return result
    except OSError as error:
        add_error(result, path, error)
        result["status"] = "failed"
        return result

    if stat.S_ISLNK(root_stat.st_mode):
        return result

    if stat.S_ISREG(root_stat.st_mode):
        result["size"] = root_stat.st_size
        result["files"] = 1
        return result

    if not stat.S_ISDIR(root_stat.st_mode):
        return result

    directories = [path]

    while directories:
        current_directory = directories.pop()

        try:
            with os.scandir(current_directory) as entries:
                for entry in entries:
                    entry_path = Path(entry.path)

                    try:
                        entry_stat = entry.stat(follow_symlinks=False)

                        if stat.S_ISLNK(entry_stat.st_mode):
                            continue

                        if stat.S_ISDIR(entry_stat.st_mode):
                            directories.append(entry_path)

                        elif stat.S_ISREG(entry_stat.st_mode):
                            inode = (
                                entry_stat.st_dev,
                                entry_stat.st_ino,
                            )

                            if inode in visited_inodes:
                                continue

                            visited_inodes.add(inode)

                            result["size"] += entry_stat.st_size
                            result["files"] += 1

                    except OSError as error:
                        add_error(result, entry_path, error)

        except OSError as error:
            add_error(result, current_directory, error)

    return result




def scan_paths(paths: list[Path]) -> dict:
    """Scan multiple paths and keep individual path results."""

    result = create_result()
    result["details"] = []

    path_results = []

    for path in paths:
        path_result = get_directory_size(path)
        path_results.append(path_result)

        result["details"].append({
            "path": str(path),
            "size": path_result["size"],
            "files": path_result["files"],
            "errors": path_result["errors"],
            "status": path_result["status"],
        })

        merge_results(result, path_result)

    successful = [
        item for item in path_results
        if item["status"] in ("completed", "partial")
    ]

    failed = [
        item for item in path_results
        if item["status"] == "failed"
    ]

    if successful:
        if failed or any(
            item["status"] == "partial"
            for item in successful
        ):
            result["status"] = "partial"
        else:
            result["status"] = "completed"

    elif failed:
        result["status"] = "failed"

    else:
        # All paths are missing. This is valid for optional paths.
        result["status"] = "completed"

    return result




def scan_user_cache() -> dict:
    """Scan user cache, excluding separately scanned categories."""

    cache_path = HOME / ".cache"

    result = create_result()
    result["details"] = []

    try:
        with os.scandir(cache_path) as entries:
            for entry in entries:
                if entry.name in EXCLUDED_CACHE_DIRS:
                    continue

                if entry.is_symlink():
                    continue

                path_result = get_directory_size(Path(entry.path))

                result["details"].append({
                    "path": entry.path,
                    "size": path_result["size"],
                    "files": path_result["files"],
                    "errors": path_result["errors"],
                    "status": path_result["status"],
                })

                merge_results(result, path_result)

    except FileNotFoundError:
        result["status"] = "missing"
        return result

    except OSError as error:
        add_error(result, cache_path, error)
        result["status"] = "failed"
        return result

    if result["errors"] > 0 and result["status"] != "failed":
        result["status"] = "partial"

    return result



def scan_browser_cache() -> dict:
    """Scan known browser cache directories."""

    return scan_paths(BROWSER_CACHE_PATHS)


def scan_category(key: str) -> dict:
    """Scan one supported cleanup category."""

    if key == "pacman_cache":
        paths = [Path("/var/cache/pacman/pkg")]

    elif key == "system_logs":
        paths = [Path("/var/log")]

    elif key == "temporary_files":
        paths = [
            Path("/tmp"),
            Path("/var/tmp"),
        ]

    elif key == "thumbnails":
        paths = [HOME / ".cache/thumbnails"]

    elif key == "browser_cache":
        return scan_browser_cache()

    elif key == "user_cache":
        return scan_user_cache()

    else:
        raise ValueError(f"Unknown category: {key}")

    return scan_paths(paths)


def format_size(size: int) -> str:
    """Convert bytes into a readable size."""

    units = ["B", "KB", "MB", "GB", "TB"]
    value = float(size)

    for unit in units:
        if value < 1024 or unit == "TB":
            return f"{value:.2f} {unit}"

        value /= 1024

    return f"{value:.2f} TB"
