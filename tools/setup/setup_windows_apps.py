"""Install missing audio and engraving applications through WinGet."""

import logging
import os
import shutil
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from setup_plogue import aria_ready, install_plogue
from setup_process import SetupError, run_setup_command
from setup_python import installed_tool


@dataclass(frozen=True)
class WindowsApp:
    title: str
    package: str
    website: str
    detect: Callable[[], Path | None]
    install: Callable[[], None] | None = None


def _sforzando() -> Path | None:
    if not aria_ready():
        return None
    roots = [Path(value) / suffix for key, suffix in (
        ("CommonProgramW6432", "VST3"), ("CommonProgramFiles", "VST3"),
        ("LOCALAPPDATA", "Programs/Common/VST3"),
    ) if (value := os.environ.get(key))]
    return next((candidate for root in roots for candidate in root.rglob("sforzando.vst3")
                 if candidate.is_file() or candidate.is_dir()), None)


def _visual_cpp() -> Path | None:
    windows = os.environ.get("SystemRoot")
    if not windows:
        return None
    library = Path(windows) / "System32"
    required = ("msvcp140.dll", "vcruntime140.dll", "vcruntime140_1.dll")
    return library if all((library / name).is_file() for name in required) else None


_VISUAL_CPP = WindowsApp(
    "Microsoft Visual C++ Redistributable", "Microsoft.VCRedist.2015+.x64",
    "https://learn.microsoft.com/cpp/windows/latest-supported-vc-redist", _visual_cpp,
)


def prepare_native_runtime(*, check: bool) -> None:
    _prepare_app(_VISUAL_CPP, check=check)



_APPS = (
    WindowsApp("REAPER", "Cockos.REAPER", "https://www.reaper.fm/download.php",
               lambda: installed_tool("reaper")),
    WindowsApp("LilyPond", "LilyPond.LilyPond", "https://lilypond.org/download.html",
               lambda: installed_tool("lilypond")),
    WindowsApp("sforzando VST3", "plogue.sforzando", "https://www.plogue.com/products/sforzando.html", _sforzando, install_plogue),
)


def _install_app(app: WindowsApp) -> None:
    winget = shutil.which("winget.exe")
    if not winget:
        raise SetupError("WinGet is unavailable. Install or register Microsoft App Installer, "
                         f"or install {app.title} from {app.website}, then rerun setup.cmd.")
    run_setup_command(f"Installing {app.title}", [winget, "install", "--id", app.package, "--exact",
                      "--source", "winget", "--architecture", "x64", "--silent", "--disable-interactivity",
                      "--accept-source-agreements", "--accept-package-agreements"])


def _prepare_app(app: WindowsApp, *, check: bool) -> None:
    detected = app.detect()
    if not detected and not check:
        if app.install is None:
            _install_app(app)
        else:
            app.install()
        detected = app.detect()
    if not detected:
        raise SetupError(f"{app.title} is not visible to Serenda. Check {app.website} and the setup guide.")
    logging.info("%s ready at %s", app.title, detected)


def prepare_apps(*, check: bool) -> list[str]:
    failures: list[str] = []
    for app in _APPS:
        try:  # lawcheck: L001 a failed vendor installer must not prevent unrelated apps being installed
            _prepare_app(app, check=check)
        except (SetupError, OSError) as error:
            logging.error("%s: %s", app.title, error)
            failures.append(app.title)
    return failures
