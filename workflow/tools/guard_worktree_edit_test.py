r"""Falsifiable checks for the worktree-edit guard (`guard_worktree_edit.py`).

The guard decides "the main checkout" by IDENTITY -- the working tree whose `.git` is a
directory, found from the guard's own checkout through its gitfile and `commondir` -- and
compares a target to it as a resolved path, component by component. The old rule matched a
path component spelled 'serenda', which refused `D:\downloads\serenda\...` (no checkout at
all) and let a case variant, a `..` traversal or a relative path into the real main checkout
through.

Must-reject: every spelling of a main-checkout path (plain, forward-slashed, Git Bash's
`/d/...`, case-folded, traversed, extended-length `\\?\`, a nested worktree inside it) is
refused. Must-allow: a worktree, the downloads folder, a name that merely starts with
'serenda', another drive -- and the `\\?\` spelling of each allowed path is allowed the same.
`git rev-parse` is the independent oracle for the root.
"""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import guard_worktree_edit as guard  # noqa: E402

_GUARD: Path = Path(__file__).resolve().parent / "guard_worktree_edit.py"
_CHECKOUT: Path = Path(__file__).resolve().parents[2]
_ROOT: Path = Path("D:/projects/serenda")
_EXTENDED: str = "\\\\?\\"


def _main_repo(tmp_path: Path) -> Path:
    """A fake main checkout: `serenda/` whose `.git` is a directory."""
    main: Path = tmp_path / "projects" / "serenda"
    (main / ".git").mkdir(parents=True)
    return main


def _linked(*, main: Path, checkout: Path, name: str, gitdir: str) -> None:
    """Register *checkout* as linked worktree *name* of *main*, its gitfile saying *gitdir*."""
    admin: Path = main / ".git" / "worktrees" / name
    admin.mkdir(parents=True)
    (admin / "commondir").write_text("../..\n", encoding="utf-8")
    checkout.mkdir(parents=True)
    (checkout / ".git").write_text(f"gitdir: {gitdir}\n", encoding="utf-8")


def check_the_main_checkout_is_its_own_root(tmp_path: Path) -> None:
    main: Path = _main_repo(tmp_path)
    assert guard.main_root(checkout=main) == main.resolve()


def check_a_linked_worktree_finds_its_main_checkout(tmp_path: Path) -> None:
    main: Path = _main_repo(tmp_path)
    worktree: Path = tmp_path / "projects" / "serenda-wt" / "t"
    _linked(main=main, checkout=worktree, name="t",
            gitdir=(main / ".git" / "worktrees" / "t").as_posix())
    assert guard.main_root(checkout=worktree) == main.resolve()


def check_a_relative_gitdir_is_read_against_the_worktree(tmp_path: Path) -> None:
    # git's worktree.useRelativePaths writes the gitfile relative to the worktree.
    main: Path = _main_repo(tmp_path)
    worktree: Path = tmp_path / "projects" / "serenda-wt" / "t"
    _linked(main=main, checkout=worktree, name="t", gitdir="../../serenda/.git/worktrees/t")
    assert guard.main_root(checkout=worktree) == main.resolve()


def check_a_nested_worktree_finds_the_main_checkout(tmp_path: Path) -> None:
    main: Path = _main_repo(tmp_path)
    nested: Path = main / ".claude" / "worktrees" / "n"
    _linked(main=main, checkout=nested, name="n",
            gitdir=(main / ".git" / "worktrees" / "n").as_posix())
    assert guard.main_root(checkout=nested) == main.resolve()


def check_a_gitfile_that_names_no_gitdir_is_refused(tmp_path: Path) -> None:
    """MUST-REJECT: a `.git` file that is not a gitfile names no main checkout; the guard says
    so rather than guess one."""
    broken: Path = tmp_path / "broken"
    broken.mkdir()
    (broken / ".git").write_text("not a gitfile\n", encoding="utf-8")
    with pytest.raises(AssertionError, match="cannot find the main checkout"):
        guard.main_root(checkout=broken)


def check_the_root_agrees_with_git() -> None:
    """The independent oracle: from this checkout, the guard's main root is exactly the parent of
    the common git dir git itself reports."""
    common: str = subprocess.run(
        ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
        cwd=_CHECKOUT, capture_output=True, text=True, check=True).stdout.strip()
    assert guard.main_root(checkout=_CHECKOUT) == Path(common).resolve().parent


_REFUSED: tuple[str, ...] = (
    r"D:\projects\serenda\CLAUDE.md",
    "D:/projects/serenda/src/x.py",
    r"d:\PROJECTS\Serenda\CLAUDE.md",
    r"D:\projects\serenda-wt\..\serenda\CLAUDE.md",
    "/d/projects/serenda/CLAUDE.md",
    r"D:\projects\serenda\.claude\worktrees\n\x.py",
    r"D:\projects\serenda\publish\009_x\README.md",
    r"D:\projects\serenda",
)
_ALLOWED: tuple[str, ...] = (
    r"D:\downloads\serenda\x\README.md",
    r"D:\projects\serenda-wt\cello-c4\src\x.py",
    r"D:\projects\serendafoo\x",
    r"C:\Users\Momo\.claude\projects\D--projects-serenda\memory\MEMORY.md",
    r"C:\Users\Momo\AppData\Local\Temp\claude\D--projects-serenda\x\scratchpad\a.txt",
)


def check_main_checkout_paths_are_refused() -> None:
    """MUST-REJECT: every spelling of a path inside the main checkout, and each one's
    extended-length form (which the old rule refused and a lexical compare would pass)."""
    for path in _REFUSED:
        assert guard.in_main_checkout(path=path, root=_ROOT), f"{path} must be refused"
    for path in _REFUSED[:4] + _REFUSED[5:]:   # the MSYS form has no extended-length spelling
        extended: str = _EXTENDED + path.replace("/", "\\")
        assert guard.in_main_checkout(path=extended, root=_ROOT), f"{extended} must be refused"


def check_paths_outside_the_main_checkout_pass() -> None:
    """MUST-ALLOW: a worktree (the string-prefix trap `serenda-wt`), a folder merely NAMED
    serenda (the downloads false positive), a name that starts with 'serenda', another drive --
    and the extended-length spelling of each passes the same."""
    for path in _ALLOWED:
        assert not guard.in_main_checkout(path=path, root=_ROOT), f"{path} must pass"
        extended: str = _EXTENDED + path
        assert not guard.in_main_checkout(path=extended, root=_ROOT), f"{extended} must pass"


def check_a_real_layout_is_told_apart(tmp_path: Path) -> None:
    """The same decision on directories that exist, so the resolution runs against the
    filesystem: inside the fake main checkout refused, its sibling worktree and a downloads
    folder named serenda allowed."""
    main: Path = _main_repo(tmp_path)
    (main / "src").mkdir()
    worktree: Path = tmp_path / "projects" / "serenda-wt" / "t"
    worktree.mkdir(parents=True)
    downloads: Path = tmp_path / "downloads" / "serenda"
    downloads.mkdir(parents=True)
    root: Path = guard.main_root(checkout=main)
    traversed: str = str(worktree / ".." / ".." / "serenda" / "src" / "new.py")
    for path in (str(main / "src" / "new.py"), str(main / "src" / "new.py").upper(), traversed,
                 _EXTENDED + str(main / "src" / "new.py")):
        assert guard.in_main_checkout(path=path, root=root), f"{path} must be refused"
    for path in (str(worktree / "new.py"), str(downloads / "README.md"),
                 _EXTENDED + str(downloads / "README.md")):
        assert not guard.in_main_checkout(path=path, root=root), f"{path} must pass"


def _hook(stdin: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run([sys.executable, str(_GUARD)], input=stdin,
                          capture_output=True, text=True)


def _payload(**tool_input: str) -> str:
    return json.dumps({"tool_input": tool_input})


def check_the_hook_end_to_end() -> None:
    """The real guard as the hook runs it, from THIS checkout: its main root is the one git
    reports. A main-checkout path blocks (2, 'SHARED main checkout' on stderr); the downloads
    folder -- refused by the old rule -- and a worktree pass (0); a broken payload fails OPEN
    (neither 0 nor 2)."""
    main: Path = guard.main_root(checkout=_CHECKOUT)
    in_main: str = str(main / "CLAUDE.md")
    for blocked in (_payload(file_path=in_main), _payload(notebook_path=in_main),
                    _payload(file_path=_EXTENDED + in_main)):
        result = _hook(blocked)
        assert result.returncode == 2, (blocked, result.stderr)
        assert "SHARED main checkout" in result.stderr
    for passed in (_payload(file_path=r"D:\downloads\serenda\x\README.md"),
                   _payload(file_path=r"D:\projects\serenda-wt\t\x.py"),
                   "", '{"tool_input": {}}'):
        result = _hook(passed)
        assert result.returncode == 0, (passed, result.stderr)
    for broken in ("not json", "[1]"):
        assert _hook(broken).returncode not in (0, 2), broken
