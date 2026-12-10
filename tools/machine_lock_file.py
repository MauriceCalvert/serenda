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
import os
import subprocess
from pathlib import Path
from filelock import FileLock, Timeout

REPO: Path = Path(__file__).resolve().parents[1]
LOCK_NAME: str = "serenda_heavy.lock"
HOLDER_NAME: str = "serenda_heavy.holder"


def common_git_dir() -> Path:
    """The repo's common git dir, shared by the main checkout and every worktree: where the lock lives."""
    out: str = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=REPO, capture_output=True, text=True,
                              check=True).stdout.strip()
    assert out, f"git names no common git dir for {REPO}; the machine lock lives there"
    return (REPO / out).resolve()


def open_lock(lock_dir: Path) -> FileLock:
    """A new handle on the lock file (non-inheritable, so no child process keeps the lock alive)."""
    assert lock_dir.is_dir(), f"the machine lock's directory {lock_dir} does not exist"
    return FileLock(lock_dir / LOCK_NAME)


def take(lock: FileLock) -> bool:
    """Attempt to acquire the lock, return False if it wasn't acquired."""
    try:
        lock.acquire(timeout=0)
    except Timeout:
        return False
    return True


def release(lock: FileLock) -> None:
    """Release *lock*."""
    lock.release()


def holder(lock_dir: Path) -> str:
    """The sidecar's record of the holder, or '' (none written, or emptied by a clean release)."""
    path: Path = lock_dir / HOLDER_NAME
    return path.read_text(encoding="utf-8").strip() if path.is_file() else ""


def name_holder(lock_dir: Path, record: str) -> None:
    """Write (or, with '', clear) the sidecar. Truncate-and-write, never delete: a reader may hold it open."""
    (lock_dir / HOLDER_NAME).write_text(record + "\n" if record else "", encoding="utf-8")


def status(lock_dir: Path) -> str:
    """'held by <record>', or 'free' (with the record of a holder that died holding it, if one did)."""
    lock: FileLock = open_lock(lock_dir)
    free: bool = take(lock)
    if free: release(lock)
    record: str = holder(lock_dir)
    if not free:
        return f"held by {record or '<a holder that has not named itself yet>'}"
    return f"free (its last holder died holding it: {record})" if record else "free"
