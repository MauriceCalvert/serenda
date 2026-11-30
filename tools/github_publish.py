r"""Publish the current tree of `master` to GitHub WITHOUT its history, from this repository.

    .venv\Scripts\python.exe tools\github_publish.py [--ref master] [--remote github] [--no-push]

The private history stays here. The `public` branch is a separate line of snapshot commits: each publish writes ONE
commit whose tree is the tree of *ref* and whose parent is the previous `public` tip (the first has none). Nothing
before the snapshots is reachable from `public`, so a push uploads the current files and nothing else: no old audio,
no deleted files, no private commit messages. Because `public` only ever moves forward, the push is a plain
fast-forward and a clone of the public repository updates normally.

What is published is what `master` tracks, so `.gitignore` is the whole exclusion list. Before committing, the tree is
checked: a dot folder, an audio or database file, or a file near GitHub's 100 MB limit refuses the publish, which
catches a file that was tracked by mistake. Track the published MP3 copies and regenerate the catalogue
pages before taking the snapshot.

Only `public` is ever pushed, to the remote's `main`; `master` never goes to the public remote. Add it once:

    git remote add github https://github.com/<you>/<repo>.git
"""
import argparse
import subprocess
from datetime import date
from pathlib import Path

_ROOT: Path = Path(__file__).resolve().parent.parent
BRANCH: str = "public"
REMOTE_BRANCH: str = "main"
# Not published, under any name (GitHub refuses a push with a file over 100 MB).
REFUSED_SUFFIXES: tuple[str, ...] = (".flac", ".db")
MAX_BLOB_BYTES: int = 90 * 2**20
_LOG_DIR: str = "workflow/completed"
_LISTED: int = 30


def _git(*args: str, cwd: Path = _ROOT) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def tree_files(ref: str, *, cwd: Path = _ROOT) -> list[tuple[int, str]]:
    """Every file of the tree of *ref* as (size in bytes, repo-relative path)."""
    out = subprocess.run(["git", "ls-tree", "-r", "-l", "-z", "--full-tree", ref], cwd=cwd, check=True,
                         capture_output=True, text=True, encoding="utf-8").stdout
    files: list[tuple[int, str]] = []
    for record in filter(None, out.split("\0")):
        meta, path = record.split("\t", 1)
        size = meta.split()[3]
        files.append((0 if size == "-" else int(size), path))
    return files


def refusals(files: list[tuple[int, str]], *, max_blob: int = MAX_BLOB_BYTES) -> list[str]:
    """Why the tree must not be published, one line per offending file; empty when it may."""
    reasons: list[str] = []
    for size, path in files:
        if any(part.startswith(".") for part in path.split("/")[:-1]):
            reasons.append(f"{path}: under a dot folder (local tool configuration)")
        elif path.endswith(REFUSED_SUFFIXES):
            reasons.append(f"{path}: an audio or database file")
        elif size > max_blob:
            reasons.append(f"{path}: {size / 2**20:.0f} MB, near GitHub's 100 MB file limit")
    return reasons


def _message(old_tree: str | None, new_tree: str, *, cwd: Path) -> str:
    """The commit message: the date, and the titles of the log entries the snapshot adds."""
    head = f"S\u00e9renda {date.today().isoformat()}"
    if old_tree is None:
        return f"{head}\n\nFirst publication."
    added = _git("diff-tree", "-r", "--name-only", "--diff-filter=A", old_tree, new_tree, "--", _LOG_DIR, cwd=cwd)
    titles = [Path(name).stem.split("_", 1)[-1].replace("-", " ") for name in added.splitlines()]
    shown = titles[:_LISTED] + ([f"... and {len(titles) - _LISTED} more"] if len(titles) > _LISTED else [])
    return head + ("\n\n" + "\n".join(f"- {title}" for title in shown) if shown else "")


def publish_commit(ref: str, *, branch: str = BRANCH, cwd: Path = _ROOT) -> str | None:
    """Move *branch* forward by one snapshot of *ref*'s tree and return the new commit, or None when the tree is
    already the published one. Refuses a tree that must not be published."""
    reasons = refusals(tree_files(ref, cwd=cwd))
    assert not reasons, "refusing to publish:\n  " + "\n  ".join(reasons)
    tree = _git("rev-parse", f"{ref}^{{tree}}", cwd=cwd)
    tip = subprocess.run(["git", "rev-parse", "-q", "--verify", f"refs/heads/{branch}"], cwd=cwd,
                         capture_output=True, text=True).stdout.strip() or None
    old_tree = _git("rev-parse", f"{tip}^{{tree}}", cwd=cwd) if tip else None
    if old_tree == tree:
        return None
    parents = ["-p", tip] if tip else []
    commit = _git("commit-tree", tree, *parents, "-m", _message(old_tree, tree, cwd=cwd), cwd=cwd)
    _git("update-ref", f"refs/heads/{branch}", commit, *([tip] if tip else [""]), cwd=cwd)
    return commit


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ref", default="master", help="The commit whose tree is published (default: master)")
    parser.add_argument("--remote", default="github", help="The public remote (default: github)")
    parser.add_argument("--no-push", action="store_true", help="Only write the snapshot commit")
    args = parser.parse_args()
    commit = publish_commit(args.ref)
    print(f"{BRANCH}: " + (f"new snapshot {commit[:9]} of {args.ref}" if commit else "already up to date"))
    if args.no_push:
        return
    remotes = _git("remote").split()
    assert args.remote in remotes, (
        f"no remote named {args.remote!r}; add it once: git remote add {args.remote} https://github.com/<you>/<repo>.git")
    # The refspec is explicit: only `public` goes, as the remote's `main`; never master, never --all or --mirror.
    _git("push", args.remote, f"refs/heads/{BRANCH}:refs/heads/{REMOTE_BRANCH}")
    print(f"pushed {BRANCH} to {args.remote}/{REMOTE_BRANCH}")


if __name__ == "__main__":
    main()
