
from pathlib import Path

from sweep.cleaners import planner


def mock_result(status="completed", files=10, size=1024, path="/tmp/test-cache"):
    return {
        "files": files,
        "size": size,
        "status": status,
        "details": [
            {
                "path": str(path),
                "files": files,
                "size": size,
                "status": status,
                "errors": 0,
            }
        ],
    }


def test_create_cleanup_plan(monkeypatch, tmp_path):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [tmp_path],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
                "reason": "Generated thumbnails.",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: mock_result(path=tmp_path),
    )

    plan = planner.create_cleanup_plan()

    assert len(plan) == 1
    assert plan[0]["category"] == "thumbnails"
    assert plan[0]["files"] == 10
    assert plan[0]["size"] == 1024
    assert plan[0]["reason"] == "Generated thumbnails."
    assert plan[0]["path"] == str(tmp_path)


def test_disabled_category_is_skipped(monkeypatch):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [Path("/tmp")],
                "enabled": False,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    plan = planner.create_cleanup_plan()

    assert plan == []


def test_empty_category_is_skipped(monkeypatch, tmp_path):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [tmp_path],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: mock_result(files=0, size=0),
    )

    assert planner.create_cleanup_plan() == []


def test_failed_scan_is_skipped(monkeypatch, tmp_path):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [tmp_path],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: mock_result(status="failed"),
    )

    assert planner.create_cleanup_plan() == []


def test_partial_scan_is_skipped(monkeypatch, tmp_path):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [tmp_path],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: mock_result(status="partial"),
    )

    assert planner.create_cleanup_plan() == []


def test_empty_details_are_skipped(monkeypatch, tmp_path):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [tmp_path],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: {
            "files": 10,
            "size": 1024,
            "status": "completed",
            "details": [],
        },
    )

    assert planner.create_cleanup_plan() == []


def test_empty_policy_paths_are_skipped(monkeypatch):
    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: mock_result(),
    )

    assert planner.create_cleanup_plan() == []


def test_unauthorized_path_is_rejected(monkeypatch, tmp_path):
    allowed_path = tmp_path / "allowed"
    unauthorized_path = tmp_path / "unauthorized"

    monkeypatch.setattr(
        planner,
        "CLEANUP_POLICIES",
        {
            "thumbnails": {
                "paths": [allowed_path],
                "enabled": True,
                "description": "Thumbnail cache",
                "risk": "low",
            }
        },
    )

    monkeypatch.setattr(
        planner,
        "scan_category",
        lambda key: mock_result(path=unauthorized_path),
    )

    assert planner.create_cleanup_plan() == []
