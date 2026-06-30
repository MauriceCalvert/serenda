"""PreToolUse guard: refuse Edit/Write to the SHARED main checkout (CLAUDE.md GIT).

The SOP requires every session edit to land in an EXTERNAL worktree under
serenda-wt/<topic>, never the shared main checkout serenda/ (which several
parallel sessions share). This hook makes that a checked invariant instead of a
remembered rule (the keystone: a law without a falsifiable checker is only a
suggestion). It reads the PreToolUse JSON payload on stdin, extracts the target
file path, and BLOCKS (exit 2) when that path lies in the main checkout -- a path
component named exactly 'serenda' with no 'serenda-wt' component. Worktree paths
(.../serenda-wt/<topic>/...) and everything outside the repo (memory, scratchpad)
pass.

Fail-open by construction (no try/except, L001): an unreadable/!json payload makes
Python exit non-2, which Claude Code treats as a NON-blocking error -- a broken
guard must never brick a session by refusing every edit. Only the hazard case
(valid payload, main-checkout path) fails closed. stderr is the hook contract (it
is surfaced to the model), so the IO edge writes there, not via logging.
"""
import json
import sys

_MAIN_DIR = "serenda"        # the shared main-checkout directory name
_WORKTREE_DIR = "serenda-wt"  # external worktrees live here; never blocked


def _components(*, path: str) -> list[str]:
    """The non-empty path segments, separator-agnostic (handles / and \\)."""
    return [part for part in path.replace("\\", "/").split("/") if part]


def _in_main_checkout(*, path: str) -> bool:
    """True when *path* sits in the shared main checkout: a 'serenda' component
    with no 'serenda-wt' component (a worktree path has the latter, not a bare
    'serenda', so it never matches)."""
    comps: list[str] = _components(path=path)
    return _MAIN_DIR in comps and _WORKTREE_DIR not in comps


def main() -> int:
    """Block (2) a main-checkout edit; allow (0) everything else."""
    raw: str = sys.stdin.read()
    if not raw.strip():
        return 0
    payload: dict = json.loads(raw)
    tool_input: dict = payload.get("tool_input", {})
    target: str = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    if not target or not _in_main_checkout(path=target):
        return 0
    sys.stderr.write(
        f"Edit refused: {target} is in the SHARED main checkout (serenda/). "
        "CLAUDE.md GIT requires an EXTERNAL worktree -- run wt.cmd <topic> and "
        "edit under serenda-wt/<topic> instead. (worktree-edit guard)\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
