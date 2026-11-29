"""Exercise the launcher using the shipped catalogue."""

import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import launcher
import launcher_actions
from launcher_catalogue import load_catalogue
from launcher_menu import menu
from blas_caps import BLAS_THREAD_CAPS


def check_menu_preview_and_direct_preview_dispatch_identically(monkeypatch, capsys):
    groups = load_catalogue()
    replies = iter(("2", "2", "y", "0"))
    calls = []

    def record(argv, *, env, check):
        calls.append(argv)
        assert all(env[name] == value for name, value in BLAS_THREAD_CAPS.items()) and not check
        return SimpleNamespace(returncode=0)

    monkeypatch.setattr("builtins.input", lambda _: next(replies))
    monkeypatch.setattr(launcher_actions.subprocess, "run", record)
    assert menu(groups) == 0
    assert "Numbered bundles under publish." in capsys.readouterr().out
    assert launcher.main(["publish", "rebuild", "--list"]) == 0
    assert calls[0] == calls[1]
    assert calls[0][-1] == "--list"


def check_search_returns_the_command_for_french_pages(capsys):
    assert launcher.main(["search", "French"]) == 0
    assert "tools.cmd publish indexes" in capsys.readouterr().out


def check_direct_preserves_path_arguments_and_status(monkeypatch):
    folder = r"D:\Composer Runs\Example & Variation"

    def record(argv, *, env, check):
        assert Path(argv[-2]).name == "publish_folder.py"
        assert argv[-1] == folder
        return SimpleNamespace(returncode=7)

    monkeypatch.setattr(launcher_actions.subprocess, "run", record)
    assert launcher.main(["publish", "run", folder]) == 7


def check_help_and_bad_arguments_do_not_write_indexes(monkeypatch, capsys):
    monkeypatch.setattr(launcher, "run", lambda *_: pytest.fail("Index builder was launched"))
    assert launcher.main(["publish", "indexes", "--help"]) == 0
    assert "French pages" in capsys.readouterr().out
    with pytest.raises(SystemExit) as stopped:
        launcher.main(["publish", "indexes", "--destination"])
    assert stopped.value.code == 2
