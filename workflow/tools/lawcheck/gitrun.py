"""The one seam every lawcheck git subprocess goes through (finding #0369).

lawcheck locates the repository by DISCOVERY from a directory it names: `gitdate` anchors git
at the linted file's own directory (`git -C <file dir>`), `baseline` at the root it is handed.
git has a second way to be told where the repository is -- its repository-local environment
variables -- and it EXPORTS them to hooks "so that Git commands run by the hook can correctly
locate the repository" (githooks(5)). An exported variable overrides discovery, so a git call
that is correct from a shell can be wrong inside the pre-commit hook.

Measured with a capturing pre-commit hook on git 2.42 (2026-09-15): a commit in a LINKED
WORKTREE exports `GIT_DIR` (absolute, the worktree's `.git/worktrees/<name>`), `GIT_INDEX_FILE`
(absolute) and `GIT_PREFIX`; a commit in the main checkout exports `GIT_INDEX_FILE` and
`GIT_PREFIX` but no `GIT_DIR`. With `GIT_DIR` set and no `GIT_WORK_TREE`, git takes the `-C`
directory as the top of the work tree, so `gitdate`'s absolute pathspec for a file below the
repository root matched nothing: every committed module lost its add-date, read as absent from
HEAD, and was classified NEW. A worktree's hook then enforced M008/M006 on modules those laws
grandfather, while a direct run on the same file correctly exempted them.

THE SET CLEARED IS GIT'S OWN. githooks(5) prescribes exactly this for a hook that runs git
anywhere but its own location: `unset $(git rev-parse --local-env-vars)`. That option prints
git's list of repository-local names -- `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE`,
`GIT_PREFIX`, `GIT_COMMON_DIR`, `GIT_OBJECT_DIRECTORY` and the rest, fifteen on 2.42. It is
ASKED, not restated here, so the set is complete for the git that is installed and cannot drift
when a release adds a name. The query needs no repository (it answers outside one, and under a
bogus `GIT_DIR`), so the variables it names cannot misdirect it. It is asked once per process.

Clearing is safe for every call routed here: each names its location with `-C` and reads only
committed objects (`log`, `rev-parse`, `ls-tree HEAD`, `show <rev>:<path>`). None reads the
index, so a commit's own `GIT_INDEX_FILE` is never needed.

subprocess is the sanctioned IO seam (a CLI lint tool, not the deterministic composition core),
so no try/except: a non-zero git exit is returned to the caller, which reads it as "no answer".
"""
import functools
import os
import subprocess

_GIT = "git"
# The variable whose export broke discovery (#0369). A local-env-vars list without it is not
# git's list, and clearing it would silently neutralise nothing.
_DISCOVERY_OVERRIDE = "GIT_DIR"


def parse_local_env_vars(*, listed: str) -> frozenset[str]:
    """The names in `git rev-parse --local-env-vars` output; refuses a list lacking GIT_DIR."""
    names = frozenset(listed.split())
    assert _DISCOVERY_OVERRIDE in names, (
        f"`git rev-parse --local-env-vars` did not list {_DISCOVERY_OVERRIDE} (got "
        f"{sorted(names)}); lawcheck cannot clear a hook's repository environment without it "
        "-- check that the `git` on PATH is a real git")
    return names


@functools.cache
def _local_env_vars() -> frozenset[str]:
    """git's repository-local variable names, asked of the installed git once per process."""
    done = subprocess.run(args=[_GIT, "rev-parse", "--local-env-vars"],
                          capture_output=True, text=True, check=False)
    assert done.returncode == 0, (
        f"`git rev-parse --local-env-vars` exited {done.returncode}: {done.stderr.strip()}")
    return parse_local_env_vars(listed=done.stdout)


def discovery_env() -> dict[str, str]:
    """This process's environment minus every repository-local git variable."""
    local = _local_env_vars()
    return {name: value for name, value in os.environ.items() if name not in local}


def run(*, args: list[str], text: bool) -> subprocess.CompletedProcess:
    """Run `git <args>` locating the repository by discovery alone, never by inheritance.

    The process is returned unchecked: each caller reads a non-zero exit as its own "no
    answer". *text* selects str output (True) or bytes (False).
    """
    return subprocess.run(args=[_GIT, *args], capture_output=True, text=text, check=False,
                          env=discovery_env())
