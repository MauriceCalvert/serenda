"""Give a checkout its OWN virtualenv and editable-install Serenda into it.

This is what makes ``import analysis.run`` resolve. The import root is declared once,
in pyproject.toml; this turns that declaration into a real path entry for ONE checkout.

PER CHECKOUT, NEVER GLOBAL. An editable install binds one interpreter to one source
tree. Installed into the global interpreter it would make every ``serenda-wt/<topic>``
worktree import the MAIN checkout's engine instead of its own -- a session would test
mainline while believing it was testing its branch, silently. Per-checkout venvs are
what keep parallel worktrees honest (CLAUDE.md GIT).

The cost is small by construction: ``--system-site-packages`` inherits the already
installed dependencies (ortools and friends), so nothing downloads and the venv is a
few megabytes; ``--no-build-isolation`` builds with that inherited setuptools rather
than fetching one, so provisioning works with no network. The install still RESOLVES
pyproject's declared dependencies (no ``--no-deps``): one the base interpreter satisfies
is skipped without touching the network, and one it lacks is installed into this venv.
With ``--no-deps`` a dependency installed only into the main checkout's venv
(imageio-ffmpeg, 2026-10-05) never reached a worktree, whose suite then failed to collect.

Named ``venv_setup``, not ``venv``: workflow/tools/ is a flat script dir on sys.path[0],
where a module called ``venv`` would shadow the stdlib package this very tool invokes.

Usage:
    python workflow/tools/venv_setup.py          (this checkout)
    setup.cmd                                    (from the repo root, via the shim)
"""
from __future__ import annotations

import argparse
import subprocess
import sys
from pathlib import Path

CHECKOUT_ROOT: Path = Path(__file__).resolve().parents[2]
VENV_NAME: str = ".venv"
# Where a venv puts its interpreter: Windows uses Scripts/python.exe, POSIX bin/python.
# Probed rather than assumed, so a wrong guess names itself here instead of surfacing
# later as a baffling "no module named analysis".
_VENV_INTERPRETERS: tuple[tuple[str, str], ...] = (
    ("Scripts", "python.exe"), ("bin", "python"))


def _run(*args: str) -> None:
    """Run a command, asserting success with its own stderr so a failure names its fix."""
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        args, capture_output=True, text=True)
    assert completed.returncode == 0, (
        f"{' '.join(args)} failed (exit {completed.returncode}): "
        f"{completed.stderr.strip() or completed.stdout.strip()}"
    )


def venv_python(venv_dir: Path) -> Path:
    """The interpreter inside *venv_dir*, whichever layout this platform produced."""
    found: list[Path] = [venv_dir / bin_dir / exe
                         for bin_dir, exe in _VENV_INTERPRETERS
                         if (venv_dir / bin_dir / exe).exists()]
    assert found, (
        f"no interpreter under {venv_dir}: venv creation reported success but left "
        f"nothing runnable. Delete {venv_dir} and re-run."
    )
    return found[0]


def provision(checkout: Path) -> Path:
    """Create *checkout*'s venv, editable-install it there, return the interpreter."""
    assert (checkout / "pyproject.toml").is_file(), (
        f"{checkout} has no pyproject.toml, so there is nothing to install; point this "
        f"at a Serenda checkout root."
    )
    venv_dir: Path = checkout / VENV_NAME
    _run(sys.executable, "-m", "venv", "--system-site-packages", str(venv_dir))
    python: Path = venv_python(venv_dir)
    _run(str(python), "-m", "pip", "install", "-e", str(checkout),
         "--no-build-isolation", "--quiet")
    return python


def main() -> int:
    """Provision this checkout's venv and print the interpreter to use."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Create this checkout's .venv and editable-install Serenda into it.")
    parser.parse_args()
    python: Path = provision(CHECKOUT_ROOT)
    print(f"checkout: {CHECKOUT_ROOT}", file=sys.stdout)
    print(f"python:   {python}", file=sys.stdout)
    print("Run tests and tools with that interpreter (runtests.cmd does it for you).", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
