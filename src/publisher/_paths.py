"""Filesystem anchors for the publisher, and the engine-source bootstrap.

Kept out of ``__init__.py`` (L018: package inits stay empty). Importing this
module puts ``<root>/src`` on ``sys.path`` so the publisher's engine imports
(driver, output, brief) resolve when the package is used standalone, exactly as
tools/compose.py sets up its path. Import it before any engine import.
"""

import subprocess
import sys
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

_SRC: str = str(REPO_ROOT / "src")
if _SRC not in sys.path:
    sys.path.insert(0, _SRC)
