"""The Windows launcher, on a hidden desktop or the interactive one, returns the child exit code and
terminates overdue renders; a licensed REAPER is told from an unlicensed one by its resource folder."""
import sys
import time
from pathlib import Path

import pytest

from publisher.reaper_resource import reaper_licensed, reaper_resource_dir

_win32_only = pytest.mark.skipif(sys.platform != "win32", reason="a desktop is a Win32 object")


@_win32_only
@pytest.mark.parametrize("hidden", [True, False])
def check_the_child_exit_code_is_returned(hidden: bool) -> None:
    from publisher.reaper_desktop import run_on_desktop
    code = run_on_desktop(cmd=[sys.executable, "-c", "import sys; sys.exit(3)"], timeout_s=60, hidden=hidden)
    assert code == 3


@_win32_only
@pytest.mark.parametrize("hidden", [True, False])
@pytest.mark.parametrize("monitor", [False, True])
def check_a_child_that_never_exits_is_killed_and_refused(hidden: bool, monitor: bool) -> None:
    """REJECT: a child still running at the timeout is terminated and the call throws."""
    from publisher.reaper_desktop import run_on_desktop
    started = time.monotonic()
    readings: list[int] = []
    with pytest.raises(AssertionError, match="MODAL DIALOG"):
        run_on_desktop(cmd=[sys.executable, "-c", "import time; time.sleep(120)"], timeout_s=2,
                       hidden=hidden, report=readings.append if monitor else None)
    assert readings == [], "a process without a REAPER dialog has no render percentage"
    assert time.monotonic() - started < 60, "the over-running child must be killed at the timeout"


def check_the_license_is_read_from_reapers_resource_folder(tmp_path: Path) -> None:
    portable = tmp_path / "portable"
    portable.mkdir()
    (portable / "reaper.ini").write_text("", encoding="utf-8")
    appdata = tmp_path / "appdata"
    (appdata / "REAPER").mkdir(parents=True)
    installed = tmp_path / "installed"
    installed.mkdir()
    assert reaper_resource_dir(portable / "reaper.exe", None) == portable
    assert reaper_resource_dir(installed / "reaper.exe", str(appdata)) == appdata / "REAPER"
    # REJECT: no key file is unlicensed; a key in the OTHER folder does not count.
    assert not reaper_licensed(portable / "reaper.exe", str(appdata))
    assert not reaper_licensed(installed / "reaper.exe", str(appdata))
    (portable / "reaper-license.rk").write_text("", encoding="utf-8")
    assert reaper_licensed(portable / "reaper.exe", str(appdata))
    assert not reaper_licensed(installed / "reaper.exe", str(appdata))
    (appdata / "REAPER" / "reaper-license.rk").write_text("", encoding="utf-8")
    assert reaper_licensed(installed / "reaper.exe", str(appdata))
    with pytest.raises(AssertionError, match="APPDATA is not set"):
        reaper_licensed(installed / "reaper.exe", None)
