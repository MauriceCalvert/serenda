"""The MAIN checkout's corpus, from any checkout (CLAUDE.md, Musical Analysis: the DBs live in `corpus/`, gitignored,
main checkout only). A tool run in a linked `serenda-wt` worktree reads the main checkout's `canonical.db`: git's common
dir is shared by every worktree and its parent is the main checkout, which is how the publisher finds the one
`publish/` (`publisher._paths`). A tool's `--db` still names another database outright.
"""
from __future__ import annotations

import subprocess
from pathlib import Path

_REPO: Path = Path(__file__).resolve().parents[2]


def main_checkout() -> Path:
    """The main checkout's root: the parent of the repository's common git dir; this checkout outside git."""
    result = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=str(_REPO), capture_output=True, text=True)
    if result.returncode != 0:
        return _REPO
    common: Path = Path(result.stdout.strip())
    return (common if common.is_absolute() else _REPO / common).resolve().parent


CANONICAL_DB: Path = main_checkout() / "corpus" / "canonical.db"
