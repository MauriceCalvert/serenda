"""REAPER's resource folder, and what it says about the install.

The folder is REAPER's own rule: beside reaper.exe for a portable install (a reaper.ini there), else
`REAPER` under the user's application data. A licensed REAPER keeps its key there as
`reaper-license.rk`; an unlicensed one opens an evaluation notice at every startup, which someone must
click (operator 2026-12-08: show REAPER's renders when unlicensed, hide them when licensed).
"""
from pathlib import Path

_REAPER_INI: str = "reaper.ini"   # beside reaper.exe exactly when the install is portable
_LICENSE_FILE: str = "reaper-license.rk"


def reaper_resource_dir(executable: Path, appdata: str | None) -> Path:
    """The resource folder REAPER uses for *executable*; refused when it cannot be named."""
    portable: bool = (executable.parent / _REAPER_INI).is_file()
    assert portable or appdata, (
        f"{executable} is not a portable install and APPDATA is not set, so REAPER's resource "
        f"folder cannot be found")
    return executable.parent if portable else Path(str(appdata)) / "REAPER"


def reaper_licensed(executable: Path, appdata: str | None) -> bool:
    """Whether the REAPER at *executable* holds a license key, so starts without the evaluation notice."""
    return (reaper_resource_dir(executable, appdata) / _LICENSE_FILE).is_file()
