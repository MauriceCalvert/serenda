"""Install Serenda's tracked git hooks into the shared common hooks directory.

Git hooks are not version-controlled where git looks for them, so the tracked
sources under ``workflow/tools/git_hooks/`` have to be copied into
``$(git rev-parse --git-common-dir)/hooks`` to take effect. That common dir is
shared by the main checkout and every worktree, so one install covers them all
(CLAUDE.md GIT) -- run it when no other session is mid-commit.

This installs the ``post-commit`` promoter (git_publish.py). It deliberately does
NOT touch ``pre-commit``, which the lawcheck hook owns and installs separately;
overwriting a whole hooks dir would silently disable that gate.

Usage:
    python workflow/tools/install_git_hooks.py
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

# The hooks this installer owns. pre-commit is intentionally absent -- it belongs
# to lawcheck and is installed by its own sample; clobbering it would drop the gate.
MANAGED_HOOKS: tuple[str, ...] = ("post-commit",)
HOOK_SOURCE_DIR: Path = Path(__file__).resolve().parent / "git_hooks"


def _common_hooks_dir() -> Path:
    """The shared hooks directory (absolute), where git actually looks for hooks.
    ``--git-common-dir`` -- not ``.git/hooks`` -- is load-bearing: in a worktree
    ``.git`` is a file, and the real hooks live in the common dir either way."""
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True,
    )
    assert completed.returncode == 0, (
        "cannot locate the git common dir (are you inside the repo?): "
        f"{completed.stderr.strip()}"
    )
    return Path(completed.stdout.strip()) / "hooks"


def install() -> list[Path]:
    """Copy each managed hook into the common hooks dir; return the paths written."""
    hooks_dir: Path = _common_hooks_dir()
    assert hooks_dir.is_dir(), f"hooks dir does not exist: {hooks_dir}"
    written: list[Path] = []
    for name in MANAGED_HOOKS:
        source: Path = HOOK_SOURCE_DIR / name
        assert source.is_file(), f"missing tracked hook source: {source}"
        destination: Path = hooks_dir / name
        shutil.copyfile(source, destination)
        written.append(destination)
    return written


def main() -> int:
    """Install the managed hooks and report where each landed."""
    for destination in install():
        # L016: explicit stream is the checker's sanctioned exemption for a CLI's
        # deliberate reporting (this whole tool exists to report what it installed).
        print(f"installed {destination.name} -> {destination}", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
