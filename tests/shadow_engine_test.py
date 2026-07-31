"""A shadow run must import the SHADOW's engine, not this checkout's (#0216).

The lab's whole method is: copy the tree, patch the copy's `data/`, compose in the copy,
compare. That only means anything if the composing process imports the copy. `lab_core.
run_compose` spawns `python <shadow>/tools/lab/shadow_runner.py` with cwd at the shadow
root -- and neither of those puts `<shadow>/src` on `sys.path`: running a script by path
makes `sys.path[0]` the SCRIPT's directory (`<shadow>/tools/lab`), and the editable
install's `.pth` names the real checkout. So without an explicit bootstrap the shadow
imports the real engine, every loader derives its data path from that file's location, the
patched `data/` is never read, and the lab reports the same piece for every knob setting.

Silently. That is why this is a test and not a comment: the packaging refactor (8de42a03)
removed the bootstrap as dead along with seven that really were, and nothing noticed.

The checks below run the MECHANISM against a synthetic shadow rather than a real compose --
no engine, no corpus, ~0.1s -- so the contract is pinned without a two-minute fixture.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_REPO = _HERE.parent
_SHADOW_RUNNER = _REPO / "tools" / "lab" / "shadow_runner.py"

# The prologue shadow_runner.py must have, reproduced here so the check tests the
# MECHANISM. `check_the_shadow_runner_still_carries_the_bootstrap` is what ties this
# synthetic copy back to the real file.
_BOOTSTRAP = (
    "import sys\n"
    "from pathlib import Path\n"
    "_SHADOW_ROOT = Path(__file__).resolve().parent.parent.parent\n"
    "sys.path.insert(0, str(_SHADOW_ROOT / 'src'))\n"
)
_PROBE = "import driver\nprint(driver.__file__)\n"


def _fake_shadow(tmp_path: Path, *, prologue: str) -> str:
    """A shadow tree holding its own `src/driver.py`, probed exactly as lab_core invokes
    the runner: by PATH, with cwd at the shadow root."""
    (tmp_path / "src").mkdir(parents=True, exist_ok=True)
    (tmp_path / "tools" / "lab").mkdir(parents=True, exist_ok=True)
    (tmp_path / "src" / "driver.py").write_text("MARKER = 'shadow'\n", encoding="utf-8")
    probe = tmp_path / "tools" / "lab" / "probe_runner.py"
    probe.write_text(prologue + _PROBE, encoding="utf-8")
    done = subprocess.run([sys.executable, str(probe)], cwd=str(tmp_path),
                          capture_output=True, text=True, check=True)
    return done.stdout.strip()


def check_the_bootstrap_makes_the_shadow_engine_win(tmp_path) -> None:
    resolved = Path(_fake_shadow(tmp_path, prologue=_BOOTSTRAP))
    assert resolved.parent.parent == tmp_path, (
        f"a shadow run resolved driver to {resolved}, not to the shadow at {tmp_path}")


def check_without_the_bootstrap_this_checkout_wins(tmp_path) -> None:
    """REJECT fixture, and the reason the bootstrap is not optional. Drop the prologue and
    the shadow's OWN src/driver.py loses to the editable install -- so this check fails the
    moment someone 'tidies' the bootstrap away again."""
    resolved = Path(_fake_shadow(tmp_path, prologue=""))
    assert resolved == _REPO / "src" / "driver.py", (
        f"expected the install to win without a bootstrap, got {resolved}; if this "
        f"changed, re-derive whether shadow_runner still needs its sys.path line")
    assert resolved.parent.parent != tmp_path


def check_the_shadow_runner_still_carries_the_bootstrap() -> None:
    """Ties the synthetic mechanism above to the real file. Structural on purpose: a full
    shadow compose is a two-minute fixture, and this is the one line that matters."""
    lines = [line.strip() for line in
             _SHADOW_RUNNER.read_text(encoding="utf-8").splitlines()]
    # CODE lines only. The comment above the bootstrap quotes `from driver import compose`
    # to explain what breaks without it, so a raw substring search matches the prose first
    # and reports the ordering backwards -- which is exactly what it did when written.
    code = [line for line in lines if not line.startswith("#")]
    inserts = [i for i, line in enumerate(code) if line.startswith("sys.path.insert")]
    imports = [i for i, line in enumerate(code) if line.startswith("from driver import")]
    assert inserts, (
        "tools/lab/shadow_runner.py has lost its sys.path bootstrap. It is LOAD-BEARING "
        "(#0216): without it a shadow run imports THIS checkout's engine and the lab's "
        "patched data/ is never read, so every knob setting composes the same piece.")
    assert imports, "shadow_runner.py no longer imports the engine at all"
    assert min(inserts) < min(imports), (
        "the bootstrap must precede `from driver import compose`, or the import resolves "
        "before the shadow's src/ is on the path")
