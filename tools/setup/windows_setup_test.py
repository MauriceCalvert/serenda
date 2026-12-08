"""Verify installer decisions with controlled package-manager and browser edges."""

import logging
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import setup_server
import setup_windows_apps as apps
from setup_process import SetupError


def check_missing_apps_are_installed_only_once(monkeypatch, tmp_path: Path) -> None:
    executable = tmp_path / "app.exe"
    calls: list[str] = []

    def install(app: apps.WindowsApp) -> None:
        calls.append(app.package)
        executable.touch()

    app = apps.WindowsApp("Engraver", "Vendor.Engraver", "https://example.org",
                          lambda: executable if executable.is_file() else None)
    monkeypatch.setattr(apps, "_APPS", (app,))
    monkeypatch.setattr(apps, "_install_app", install)
    assert apps.prepare_apps(check=True) == [app.title]
    assert calls == []
    assert apps.prepare_apps(check=False) == []
    assert apps.prepare_apps(check=False) == []
    assert calls == [app.package]


def check_install_failure_leaves_other_packages_eligible(monkeypatch, tmp_path: Path, caplog) -> None:
    executable = tmp_path / "next.exe"
    first = apps.WindowsApp("First", "Vendor.First", "https://example.org", lambda: None)
    second = apps.WindowsApp("Second", "Vendor.Second", "https://example.org",
                             lambda: executable if executable.is_file() else None)

    def install(app: apps.WindowsApp) -> None:
        if app is first:
            raise SetupError("Test download failed")
        executable.touch()

    monkeypatch.setattr(apps, "_APPS", (first, second))
    monkeypatch.setattr(apps, "_install_app", install)
    assert apps.prepare_apps(check=False) == [first.title]
    assert executable.is_file()
    assert "Test download failed" in caplog.text


def check_existing_composer_is_reused_when_browser_fails(monkeypatch, caplog) -> None:
    def unavailable(address: str) -> None:
        assert address == "http://127.0.0.1:8912/"
        raise OSError("No file association")

    monkeypatch.setattr(setup_server, "_existing_server", lambda: 8912)
    monkeypatch.setattr(setup_server, "_start_server", lambda: pytest.fail("Started a second server"))
    monkeypatch.setattr(setup_server.os, "startfile", unavailable, raising=False)
    with caplog.at_level(logging.INFO):
        setup_server.open_composer()
    assert "Open http://127.0.0.1:8912/ manually" in caplog.text


def check_server_state_requires_matching_instance(monkeypatch, tmp_path: Path) -> None:
    state = tmp_path / "server.txt"
    monkeypatch.setattr(setup_server, "_STATE", state)
    monkeypatch.setattr(setup_server, "_ready", lambda port, token: port == 8912 and token == "a" * 32)
    state.write_text("8912 " + "f" * 32)
    assert setup_server._existing_server() is None
    state.write_text("8912 " + "a" * 32)
    assert setup_server._existing_server() == 8912

def check_lilypond_is_discovered_before_shell_path_refresh(monkeypatch, tmp_path: Path) -> None:
    from output import pdf_compile

    executable = tmp_path / "Microsoft/WinGet/Links/lilypond.exe"
    executable.parent.mkdir(parents=True)
    executable.touch()
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    monkeypatch.setattr(pdf_compile.shutil, "which", lambda _: None)
    assert pdf_compile.lilypond_path() == executable.resolve()


def check_visual_cpp_detection_requires_the_native_libraries(monkeypatch, tmp_path: Path) -> None:
    monkeypatch.setenv("SystemRoot", str(tmp_path))
    library = tmp_path / "System32"
    library.mkdir()
    for name in ("msvcp140.dll", "vcruntime140.dll"):
        (library / name).touch()
    assert apps._visual_cpp() is None
    (library / "vcruntime140_1.dll").touch()
    assert apps._visual_cpp() == library


def check_first_run_opens_reaper_only_until_audio_is_configured(monkeypatch, tmp_path: Path) -> None:
    from setup_reaper_device import prepare_reaper_device

    executable = tmp_path / "REAPER" / "reaper.exe"
    config = tmp_path / "REAPER" / "reaper.ini"
    config.parent.mkdir()
    calls = []

    def open_reaper(label: str, command: list[str], **_: object) -> None:
        calls.append(command)
        config.write_text("[REAPER]\nmode=0\n[audioconfig]\nmode=0\n", encoding="utf-8")

    monkeypatch.setenv("APPDATA", str(tmp_path))
    monkeypatch.setattr("setup_reaper_device.installed_tool", lambda _: executable)
    monkeypatch.setattr("setup_reaper_device.run_setup_command", open_reaper)
    prepare_reaper_device()
    prepare_reaper_device()
    assert calls == [[str(executable), "-newinst"]]
