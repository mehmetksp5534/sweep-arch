
import subprocess

from sweep.integrations import pacman


def test_paccache_not_installed(monkeypatch):
    monkeypatch.setattr(pacman.shutil, "which", lambda _: None)

    result = pacman.scan_pacman_cache()

    assert result["status"] == "unavailable"
    assert result["output"] == ""


def test_no_candidate_packages(monkeypatch):
    monkeypatch.setattr(
        pacman.shutil,
        "which",
        lambda _: "/usr/bin/paccache",
    )

    monkeypatch.setattr(
        pacman.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args,
            returncode=0,
            stdout="==> no candidate packages found for pruning\n",
            stderr="",
        ),
    )

    result = pacman.scan_pacman_cache()

    assert result["status"] == "completed"
    assert result["message"] == "No candidate packages found."


def test_paccache_timeout(monkeypatch):
    monkeypatch.setattr(
        pacman.shutil,
        "which",
        lambda _: "/usr/bin/paccache",
    )

    def raise_timeout(*args, **kwargs):
        raise subprocess.TimeoutExpired("paccache", 30)

    monkeypatch.setattr(pacman.subprocess, "run", raise_timeout)

    result = pacman.scan_pacman_cache()

    assert result["status"] == "error"
    assert result["message"] == "paccache timed out."


def test_paccache_command_error(monkeypatch):
    monkeypatch.setattr(
        pacman.shutil,
        "which",
        lambda _: "/usr/bin/paccache",
    )

    monkeypatch.setattr(
        pacman.subprocess,
        "run",
        lambda *args, **kwargs: subprocess.CompletedProcess(
            args=args,
            returncode=1,
            stdout="",
            stderr="Permission denied",
        ),
    )

    result = pacman.scan_pacman_cache()

    assert result["status"] == "error"
    assert "Permission denied" in result["output"]
