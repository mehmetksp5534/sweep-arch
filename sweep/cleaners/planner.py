
from pathlib import Path

from sweep.cleaners.policies import CLEANUP_POLICIES
from sweep.scanner import scan_category


def create_cleanup_plan() -> list[dict]:
    """Create a cleanup plan without modifying any files."""

    plan = []

    for key, policy in CLEANUP_POLICIES.items():
        if not policy.get("enabled", False):
            continue

        allowed_paths = policy.get("paths", [])

        if not allowed_paths:
            continue

        result = scan_category(key)

        if result.get("status") != "completed":
            continue

        if result.get("files", 0) <= 0:
            continue

        for path_info in result.get("details", []):
            if path_info.get("status") != "completed":
                continue

            if path_info.get("files", 0) <= 0:
                continue

            scanned_path = Path(path_info["path"])

            if not any(
                scanned_path == Path(allowed_path)
                for allowed_path in allowed_paths
            ):
                continue

            plan.append({
                "category": key,
                "description": policy["description"],
                "path": str(scanned_path),
                "files": path_info["files"],
                "size": path_info["size"],
                "reason": policy.get(
                    "reason",
                    "Generated cache files",
                ),
                "risk": policy["risk"],
                "status": path_info["status"],
            })

    return plan
