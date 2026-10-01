"""The machine lock's FILE half (`tools/machine_lock.py` is the job half and the CLI): where the lock lives, the OS
lock on it, and the sidecar that names its holder.

The lock is byte 0 of `serenda_heavy.lock` in the repo's COMMON git dir (`git rev-parse --git-common-dir`): one file
for the main checkout and every worktree, never tracked. `msvcrt.locking` locks it on an open handle, and the OS
drops that lock when the handle closes or its process dies, however it dies -- no stale lock, no pid file to clean.
The sidecar, `serenda_heavy.holder`, is one line of text naming the holder; a clean release empties it, so a record
beside a free lock is a holder that died holding it.
"""
from __future__ import annotations

import errno
import msvcrt
import os
import subprocess
from pathlib import Path

REPO: Path = Path(__file__).resolve().parents[1]
LOCK_NAME: str = "serenda_heavy.lock"
HOLDER_NAME: str = "serenda_heavy.holder"


def common_git_dir() -> Path:
    """The repo's common git dir, shared by the main checkout and every worktree: where the lock lives."""
    out: str = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=REPO, capture_output=True, text=True,
                              check=True).stdout.strip()
    assert out, f"git names no common git dir for {REPO}; the machine lock lives there"
    return (REPO / out).resolve()


def open_lock(lock_dir: Path) -> int:
    """A new handle on the lock file (non-inheritable, so no child process keeps the lock alive)."""
    assert lock_dir.is_dir(), f"the machine lock's directory {lock_dir} does not exist"
    return os.open(lock_dir / LOCK_NAME, os.O_RDWR | os.O_CREAT)


def take(fd: int) -> bool:
    """Lock byte 0 through *fd* without waiting: True when this handle now holds it, False when another handle does."""
    os.lseek(fd, 0, os.SEEK_SET)
    try:  # lawcheck: L001 msvcrt.locking reports a lock another handle holds only by raising OSError; that refusal is the answer
        msvcrt.locking(fd, msvcrt.LK_NBLCK, 1)
    except OSError as exc:
        assert exc.errno in (errno.EACCES, errno.EDEADLOCK), f"the machine lock failed, not held elsewhere: {exc}"
        return False
    return True


def release(fd: int) -> None:
    """Unlock the byte *fd* holds and close the handle."""
    os.lseek(fd, 0, os.SEEK_SET)
    msvcrt.locking(fd, msvcrt.LK_UNLCK, 1)
    os.close(fd)


def holder(lock_dir: Path) -> str:
    """The sidecar's record of the holder, or '' (none written, or emptied by a clean release)."""
    path: Path = lock_dir / HOLDER_NAME
    return path.read_text(encoding="utf-8").strip() if path.is_file() else ""


def name_holder(lock_dir: Path, record: str) -> None:
    """Write (or, with '', clear) the sidecar. Truncate-and-write, never delete: a reader may hold it open."""
    (lock_dir / HOLDER_NAME).write_text(record + "\n" if record else "", encoding="utf-8")


def status(lock_dir: Path) -> str:
    """'held by <record>', or 'free' (with the record of a holder that died holding it, if one did)."""
    fd: int = open_lock(lock_dir)
    free: bool = take(fd)
    (release if free else os.close)(fd)
    record: str = holder(lock_dir)
    if not free:
        return f"held by {record or '<a holder that has not named itself yet>'}"
    return f"free (its last holder died holding it: {record})" if record else "free"
