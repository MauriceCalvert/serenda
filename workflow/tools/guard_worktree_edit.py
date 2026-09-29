"""PreToolUse guard: refuse Edit/Write to the SHARED main checkout (CLAUDE.md GIT).

The SOP requires every session edit to land in an EXTERNAL worktree under
serenda-wt/<topic>, never the shared main checkout (which several parallel sessions
share). This hook makes that a checked invariant instead of a remembered rule. It reads
the PreToolUse JSON payload on stdin, takes the target file path, and BLOCKS (exit 2)
when that path lies inside the main checkout.

IDENTITY, NOT NAME. The main checkout is the working tree whose `.git` is a DIRECTORY.
The guard finds it from its OWN checkout (the one the hook runs from): there `.git` is
that directory, or, in a linked worktree, a gitfile naming the worktree's admin dir,
whose `commondir` names the shared `.git` -- the main checkout is its parent. That is
what `git rev-parse --git-common-dir` reports, read from two small files with no git
process. No folder name is consulted, so `D:\\downloads\\serenda\\...`, `serendafoo` and
every serenda-wt worktree pass, where the old rule (a path component spelled 'serenda')
refused the first.

The target is compared as a resolved path, component by component: Git Bash's `/d/...`
is read as `D:/...`, an extended-length `\\\\?\\` (or `\\\\.\\`) prefix is stripped, the path is
made absolute and resolved through any existing link or short name, and case is folded
where the filesystem folds it. So a case variant, a `..` traversal, a relative path, a
forward-slashed or an extended-length spelling of a main-checkout path is refused like
the plain one. Refused too, as before: a worktree NESTED inside the main checkout
(`.claude/worktrees/<n>`; git_sop.md forbids them), and the main checkout's gitignored
folders (publish/, output/, corpus/).

What it does NOT guard: only the tools the hook's matcher names (Edit, Write,
NotebookEdit; `.claude/settings.json`) reach it. A shell command or another file tool
writes unguarded.

Fail-OPEN, by construction (no try/except, L001): an empty payload passes; an
unparseable or non-object payload, a `.git` or `commondir` it cannot read, or a path the
OS cannot resolve makes Python exit 1, which Claude Code treats as a NON-blocking error
surfaced to the model -- a broken guard must not brick a session. Only the hazard case
(a readable payload naming a main-checkout path) fails closed. The hook command in
`.claude/settings.json` keeps a MISSING script fail-open too: it runs this file from
`$CLAUDE_PROJECT_DIR` only when the file exists, and otherwise prints "worktree-edit guard
not run" and exits 1 (bare `python` on an absent file would exit 2, a BLOCK of every edit).
stderr is the hook contract (it is surfaced to the model), so the IO edge writes there,
not via logging.
"""
import json
import os
import re
import sys
from pathlib import Path


def main_root(*, checkout: Path) -> Path:
    """The main checkout of the repository *checkout* belongs to, resolved: *checkout*
    itself when its `.git` is a directory, else the parent of the common git dir its
    gitfile's admin dir names (`gitdir:` absolute, or relative to *checkout*; `commondir`
    relative to the admin dir)."""
    gitfile_prefix: str = "gitdir: "
    dot_git: Path = checkout / ".git"
    if dot_git.is_dir():
        return checkout.resolve()
    record: str = dot_git.read_text(encoding="utf-8").strip()
    assert record.startswith(gitfile_prefix), (
        f"{dot_git} is neither a git directory nor a gitfile ({record[:40]!r}): the "
        f"worktree-edit guard cannot find the main checkout -- repair the worktree's .git")
    admin: Path = checkout / record[len(gitfile_prefix):]
    common: str = (admin / "commondir").read_text(encoding="utf-8").strip()
    return (admin / common).resolve().parent


def _normalised(*, path: str) -> str:
    """*path* as one spelling per file: MSYS drive mapped, namespace prefix stripped,
    absolute, resolved through existing links, case folded where the OS folds it."""
    msys_drive: re.Pattern[str] = re.compile(r"^/([A-Za-z])/")
    unc_namespace: re.Pattern[str] = re.compile(r"^[\\/]{2}[?.][\\/]UNC[\\/]", re.IGNORECASE)
    namespace: re.Pattern[str] = re.compile(r"^[\\/]{2}[?.][\\/]")
    plain: str = unc_namespace.sub(lambda _m: "//", path, count=1)
    plain = namespace.sub("", plain, count=1)
    plain = msys_drive.sub(lambda m: f"{m.group(1)}:/", plain, count=1)
    return os.path.normcase(os.path.realpath(plain))


def in_main_checkout(*, path: str, root: Path) -> bool:
    """True when *path* is *root* or lies inside it. Both are normalised the same way and
    compared by PATH COMPONENT (never a string prefix), so `serenda-wt` is not inside
    `serenda`, and a path on another drive simply differs in its first component."""
    top: tuple[str, ...] = Path(_normalised(path=str(root))).parts
    return Path(_normalised(path=path)).parts[:len(top)] == top


def main() -> int:
    """Block (2) a main-checkout edit; allow (0) everything else."""
    raw: str = sys.stdin.read()
    if not raw.strip():
        return 0
    payload: dict = json.loads(raw)
    tool_input: dict = payload.get("tool_input", {})
    target: str = tool_input.get("file_path") or tool_input.get("notebook_path") or ""
    if not target:
        return 0
    root: Path = main_root(checkout=Path(__file__).resolve().parents[2])
    if not in_main_checkout(path=target, root=root):
        return 0
    sys.stderr.write(
        f"Edit refused: {target} is inside the SHARED main checkout ({root}). "
        "CLAUDE.md GIT requires an EXTERNAL worktree -- run wt.cmd <topic> and "
        "edit under serenda-wt/<topic> instead. (worktree-edit guard)\n"
    )
    return 2


if __name__ == "__main__":
    sys.exit(main())
