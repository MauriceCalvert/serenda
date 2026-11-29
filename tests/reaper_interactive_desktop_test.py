"""The interactive Windows launcher returns the child exit code and terminates overdue renders."""
import sys
import time

import pytest

pytestmark = pytest.mark.skipif(sys.platform != "win32", reason="a desktop is a Win32 object")


def check_the_child_exit_code_is_returned() -> None:
    from publisher.reaper_interactive_desktop import run_on_interactive_desktop
    code = run_on_interactive_desktop(cmd=[sys.executable, "-c", "import sys; sys.exit(3)"], timeout_s=60)
    assert code == 3


@pytest.mark.parametrize("monitor", [False, True])
def check_a_child_that_never_exits_is_killed_and_refused(monitor: bool) -> None:
    """REJECT: a child still running at the timeout is terminated and the call throws."""
    from publisher.reaper_interactive_desktop import run_on_interactive_desktop
    started = time.monotonic()
    readings: list[int] = []
    with pytest.raises(AssertionError, match="MODAL DIALOG"):
        run_on_interactive_desktop(cmd=[sys.executable, "-c", "import time; time.sleep(120)"],
                              timeout_s=2, report=readings.append if monitor else None)
    assert readings == [], "a process without a REAPER dialog has no render percentage"
    assert time.monotonic() - started < 60, "the over-running child must be killed at the timeout"
