import os

from sweep.scanner import get_directory_size
from sweep.scanner import scan_paths, merge_results, create_result

import sweep.scanner as scanner
from sweep.scanner import scan_user_cache

def test_empty_directory(tmp_path):
    result = get_directory_size(tmp_path)

    assert result["size"] == 0
    assert result["files"] == 0
    assert result["errors"] == 0
    assert result["status"] == "completed"


def test_file_size(tmp_path):
    file = tmp_path / "example.txt"
    file.write_bytes(b"Hello Sweep!")

    result = get_directory_size(tmp_path)

    assert result["size"] == 12
    assert result["files"] == 1


def test_nested_directories(tmp_path):
    nested = tmp_path / "folder" / "subfolder"
    nested.mkdir(parents=True)

    (tmp_path / "first.txt").write_bytes(b"12345")
    (nested / "second.txt").write_bytes(b"1234567890")

    result = get_directory_size(tmp_path)

    assert result["size"] == 15
    assert result["files"] == 2


def test_missing_directory(tmp_path):
    missing = tmp_path / "does_not_exist"

    result = get_directory_size(missing)

    assert result["size"] == 0
    assert result["files"] == 0
    assert result["errors"] == 0
    assert result["status"] == "missing"


def test_symbolic_link_is_not_followed(tmp_path):
    target = tmp_path / "target.txt"
    target.write_bytes(b"Important data")

    link = tmp_path / "link.txt"
    link.symlink_to(target)

    result = get_directory_size(tmp_path)

    assert result["files"] == 1
    assert result["size"] == len(b"Important data")


def test_hardlink_is_not_counted_twice(tmp_path):
    original = tmp_path / "original.txt"
    original.write_bytes(b"Some data")

    hardlink = tmp_path / "hardlink.txt"

    try:
        os.link(original, hardlink)
    except OSError:
        return

    result = get_directory_size(tmp_path)

    assert result["files"] == 1
    assert result["size"] == len(b"Some data")


from sweep.scanner import add_error


def test_permission_error():
    from pathlib import Path

    result = {
        "size": 0,
        "files": 0,
        "errors": 0,
        "skipped": 0,
        "error_details": [],
        "status": "completed",
    }

    error = PermissionError(13, "Permission denied")

    add_error(result, Path("/restricted"), error)

    assert result["errors"] == 1
    assert result["skipped"] == 1
    assert result["status"] == "partial"
    assert len(result["error_details"]) == 1
    assert result["error_details"][0]["type"] == "permission_denied"


def test_error_details_limit():
    from pathlib import Path

    result = {
        "size": 0,
        "files": 0,
        "errors": 0,
        "skipped": 0,
        "error_details": [],
        "status": "completed",
    }

    for index in range(25):
        error = PermissionError(13, "Permission denied")
        add_error(result, Path(f"/restricted/{index}"), error)

    assert result["errors"] == 25
    assert result["skipped"] == 25
    assert len(result["error_details"]) == 10


from sweep.scanner import scan_paths, merge_results, create_result


def test_scan_multiple_paths(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"

    first.mkdir()
    second.mkdir()

    (first / "one.txt").write_bytes(b"12345")
    (second / "two.txt").write_bytes(b"1234567890")

    result = scan_paths([first, second])

    assert result["files"] == 2
    assert result["size"] == 15
    assert len(result["details"]) == 2
    assert result["status"] == "completed"


def test_merge_partial_results():
    target = create_result()
    source = create_result()

    source["size"] = 100
    source["files"] = 5
    source["errors"] = 2
    source["skipped"] = 2
    source["status"] = "partial"

    merge_results(target, source)

    assert target["size"] == 100
    assert target["files"] == 5
    assert target["errors"] == 2
    assert target["skipped"] == 2
    assert target["status"] == "partial"


def test_merge_failed_result():
    target = create_result()
    source = create_result()

    source["status"] = "failed"

    merge_results(target, source)

    assert target["status"] == "failed"


def test_scan_paths_with_missing_directory(tmp_path):
    existing = tmp_path / "existing"
    missing = tmp_path / "missing"

    existing.mkdir()
    (existing / "test.txt").write_bytes(b"Hello")

    result = scan_paths([existing, missing])

    assert result["files"] == 1
    assert result["size"] == 5
    assert result["status"] == "completed"
    assert result["details"][0]["status"] == "completed"
    assert result["details"][1]["status"] == "missing"


def test_scan_paths_when_all_directories_are_missing(tmp_path):
    first = tmp_path / "first"
    second = tmp_path / "second"

    result = scan_paths([first, second])

    assert result["files"] == 0
    assert result["errors"] == 0
    assert result["status"] == "completed"
    assert all(
        detail["status"] == "missing"
        for detail in result["details"]
    )


def test_scan_user_cache_missing(monkeypatch, tmp_path):
    monkeypatch.setattr(scanner, "HOME", tmp_path)

    result = scan_user_cache()

    assert result["status"] == "missing"
    assert result["files"] == 0
    assert result["errors"] == 0


def test_scan_user_cache_empty(monkeypatch, tmp_path):
    cache = tmp_path / ".cache"
    cache.mkdir()

    monkeypatch.setattr(scanner, "HOME", tmp_path)

    result = scan_user_cache()

    assert result["status"] == "completed"
    assert result["files"] == 0
    assert result["errors"] == 0


def test_scan_user_cache_with_file(monkeypatch, tmp_path):
    cache = tmp_path / ".cache"
    cache.mkdir()

    (cache / "example.txt").write_bytes(b"123456789")

    monkeypatch.setattr(scanner, "HOME", tmp_path)

    result = scan_user_cache()

    assert result["status"] == "completed"
    assert result["files"] == 1
    assert result["size"] == 9
