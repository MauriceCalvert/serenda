"""Create an external git worktree for a parallel Serenda work session.

Serenda's git model (CLAUDE.md) keeps ``master`` as the single shared
integration line and forbids working on it directly. Each session works on its
own branch in an EXTERNAL worktree -- a *sibling* of the repo under
``serenda-wt/``, never nested inside ``serenda/`` where a broken ``.git``
gitfile could silently fall through to the main checkout. This tool builds that
worktree to spec: a ``s/<topic>`` branch off ``master``, checked out at
``serenda-wt/<topic>``.

It fails loudly -- before touching git -- if the topic, the target directory,
or the branch would collide, so a half-made worktree is never left behind.

It then gives the worktree its OWN virtualenv and editable-installs the project
into it. That install is what makes ``import analysis.run`` resolve, and it MUST
be per-worktree: an editable install binds one interpreter to one checkout, so a
global one would make every worktree silently import the MAIN checkout's engine
(pyproject.toml). ``--system-site-packages`` inherits the already-installed
dependencies, so this costs seconds and megabytes, not a dependency download.

Usage:
    python workflow/tools/wt.py <topic>
    wt.cmd <topic>                      (from the repo root, via the shim)

<topic> is a flat slug (letters, digits, '.', '_', '-'). The branch becomes
``s/<topic>`` and the worktree ``serenda-wt/<topic>``. A '/' in <topic> is
rejected: the branch ``s/a/b`` collides with a shorter ``s/a`` ref in git's
ref store and one of them is silently deleted (CLAUDE.md).
"""
from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

import venv_setup

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
WORKTREE_PARENT_NAME: str = "serenda-wt"
BRANCH_PREFIX: str = "s/"
INTEGRATION_REF: str = "master"
TOPIC_PATTERN: re.Pattern[str] = re.compile(r"^[A-Za-z0-9._-]+$")


def validate_topic(topic: str) -> None:
    """A topic must be a single flat slug. A '/' would make the branch
    ``s/<a>/<b>``, which collides with ``s/<a>`` in git's ref store and deletes
    one of them; spaces and other punctuation break path or ref handling."""
    assert topic, (
        "topic must not be empty -- pass it as the one argument, "
        "e.g. wt.cmd figure-trading"
    )
    assert TOPIC_PATTERN.match(topic), (
        f"topic {topic!r} is not a flat slug; use only letters, digits, '.', "
        f"'_', '-'. In particular no '/': the branch s/{topic} would collide "
        f"with a shorter s/ ref and one would be silently deleted."
    )


def branch_name(topic: str) -> str:
    """The branch for a topic: the flat ``s/<topic>`` Serenda names branches."""
    return f"{BRANCH_PREFIX}{topic}"


def worktree_dir(repo_root: Path, topic: str) -> Path:
    """The worktree path: a sibling of the repo, never nested inside it."""
    return repo_root.parent / WORKTREE_PARENT_NAME / topic


def _git(repo_root: Path, *args: str) -> str:
    """Run a git command in *repo_root* and return its stdout. Asserts success
    with the command and git's own stderr, so a failure names its own fix."""
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "-C", str(repo_root), *args],
        capture_output=True,
        text=True,
    )
    assert completed.returncode == 0, (
        f"git {' '.join(args)} failed (exit {completed.returncode}): "
        f"{completed.stderr.strip()}"
    )
    return completed.stdout


def branch_exists(repo_root: Path, branch: str) -> bool:
    """True iff a local branch named *branch* already exists."""
    completed: subprocess.CompletedProcess[bytes] = subprocess.run(
        ["git", "-C", str(repo_root), "show-ref", "--verify", "--quiet",
         f"refs/heads/{branch}"],
    )
    return completed.returncode == 0


# Local tool configuration, gitignored so it is never published (`.claude` holds the guard that refuses edits in the main
# checkout, `.agents` the project skills): a new worktree gets a copy from the main checkout instead of a checkout.
LOCAL_CONFIG_DIRS: tuple[str, ...] = (".claude", ".agents")
_PERSONAL_SETTINGS: str = "settings.local.json"


def copy_local_config(repo_root: Path, target: Path) -> list[str]:
    """Copy each of LOCAL_CONFIG_DIRS that exists in *repo_root* and is missing in *target*, without the personal
    `settings.local.json`; the names copied."""
    copied: list[str] = []
    for name in LOCAL_CONFIG_DIRS:
        if (repo_root / name).is_dir() and not (target / name).exists():
            shutil.copytree(repo_root / name, target / name, ignore=shutil.ignore_patterns(_PERSONAL_SETTINGS))
            copied.append(name)
    return copied


def create_worktree(repo_root: Path, topic: str) -> Path:
    """Create the ``s/<topic>`` worktree under ``serenda-wt/`` and return its
    path. Validates and checks for collisions before invoking git, so it never
    leaves a partially-made worktree behind."""
    validate_topic(topic)
    branch: str = branch_name(topic)
    target: Path = worktree_dir(repo_root, topic)
    assert not target.exists(), (
        f"worktree path already exists: {target}. Pick a fresh topic, or "
        f"prune the old worktree first (see CLAUDE.md GIT)."
    )
    assert not branch_exists(repo_root, branch), (
        f"branch {branch} already exists. Pick a fresh topic; reusing a branch "
        f"name risks a directory/file ref collision that deletes one branch."
    )
    target.parent.mkdir(parents=True, exist_ok=True)
    _git(repo_root, "worktree", "add", str(target), "-b", branch, INTEGRATION_REF)
    copy_local_config(repo_root, target)
    return target


def main() -> int:
    """Parse the topic argument, create the worktree, provision its venv, report."""
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Create an external s/<topic> worktree under serenda-wt/.",
    )
    parser.add_argument(
        "topic",
        help="flat slug; branch becomes s/<topic>, worktree serenda-wt/<topic>",
    )
    args: argparse.Namespace = parser.parse_args()
    topic: str = args.topic.strip()
    target: Path = create_worktree(repo_root=REPO_ROOT, topic=topic)
    python: Path = venv_setup.provision(target)
    # Explicit stream: L016's sanctioned exemption for deliberate stdout reporting,
    # which is what a CLI's closing summary is.
    print(f"worktree: {target}", file=sys.stdout)
    print(f"branch:   {branch_name(topic)} (off {INTEGRATION_REF})", file=sys.stdout)
    print(f"python:   {python}  (editable install of this worktree)", file=sys.stdout)
    print(f"next:     cd {target}", file=sys.stdout)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
