"""Filesystem anchors for the publisher.

Kept out of ``__init__.py`` (L018: package inits stay empty).

This module used to double as an engine-source bootstrap, putting ``<root>/src`` on
``sys.path`` so the publisher's engine imports resolved when the package was used
standalone. That is the editable install's job now (pyproject.toml), so the bootstrap
is gone and importing this module has no effect on the import system -- it is plain
data. What remains is the one thing it always did honestly: locate the canonical
``publish/`` directory.
"""

import subprocess
from pathlib import Path

# The repo root is the publisher package's great-grandparent (src/publisher/_paths.py);
# the engine sources live under <root>/src, i.e. this file's own grandparent.
REPO_ROOT: Path = Path(__file__).resolve().parent.parent.parent


def _canonical_publish_dir() -> Path:
    """The ONE publish/ collection, shared across every git worktree so the NNN_
    index is CONTINUOUS -- a linked worktree's own (usually empty) publish/ must not
    restart numbering at 001, colliding with the master collection. git's common dir
    is shared by all worktrees (a linked worktree resolves it to the MAIN worktree's
    `.git`); its parent is the main worktree root, whose publish/ is canonical.
    Falls back to this checkout's publish/ outside a git repo."""
    result = subprocess.run(
        ["git", "rev-parse", "--git-common-dir"],
        cwd=str(REPO_ROOT), capture_output=True, text=True,
    )
    if result.returncode != 0:
        return REPO_ROOT / "publish"
    common: Path = Path(result.stdout.strip())
    if not common.is_absolute():
        common = (REPO_ROOT / common).resolve()
    return common.parent / "publish"


# Published bundles live in the canonical (main-worktree) publish/, so publishing
# from any worktree takes the next free number from -- and adds to -- master's one
# collection (operator ruling 2026-07-10).
PUBLISH_DIR: Path = _canonical_publish_dir()
