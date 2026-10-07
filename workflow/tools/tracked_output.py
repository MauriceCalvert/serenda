"""Check that nothing under the root output/ directory is tracked.

`/output/` is SCRATCH: generated renders, screens, mined JSON, every one regenerable, and
gitignored as a whole (.gitignore). Material worth keeping -- a design, a stage record, a
measurement a design cites -- lives under docs/. The ignore rule alone did not hold the line:
`git add -f` walks straight past it, and by 2026-10-07 thirteen design documents had been
force-added under output/ (the fortspinnung design and plan-fidelity spec among them) and were
cited from ~100 places as if output/ were a home. They moved to docs/Tier3_Design/ that day.

Wired into validate.py, which the pre-commit hook runs, so a commit that tracks a file under
output/ is refused. It reads the INDEX, which is exactly what the commit will hold. It still
runs on its own:

    python workflow/tools/tracked_output.py

Only the ROOT output/ is scratch: src/output/ is the notation package and is source.
"""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
SCRATCH_PREFIX: str = "output/"
_FIX: str = "move it under docs/ (git mv), or git rm --cached it if it is regenerable"


def tracked_output_errors(tracked: list[str]) -> list[str]:
    """One message per tracked repo-relative path (git's forward-slash form) under the root output/."""
    return [f"{path}: tracked under the scratch dir output/ -- {_FIX}" for path in tracked
            if path.startswith(SCRATCH_PREFIX)]


def tracked_paths(root: Path = REPO_ROOT) -> list[str]:
    """Every path in the index under the root output/ directory."""
    assert root.is_dir(), (
        f"no repo root at {root} -- tracked_output resolves the repo relative to "
        f"workflow/tools/, so run it from inside the serenda repo."
    )
    completed: subprocess.CompletedProcess[str] = subprocess.run(
        ["git", "ls-files", "-z", "--", SCRATCH_PREFIX], cwd=root, capture_output=True, text=True,
    )
    assert completed.returncode == 0, f"git ls-files failed in {root}: {completed.stderr.strip()}"
    return [path for path in completed.stdout.split("\0") if path]


def main() -> int:
    """Report tracked scratch paths; return 1 if any, else 0 (L016: not print)."""
    errors: list[str] = tracked_output_errors(tracked_paths())
    if not errors:
        sys.stdout.write("OK: nothing tracked under output/\n")
        return 0
    sys.stdout.write(f"FAIL: {len(errors)} path(s) tracked under output/\n")
    for message in errors:
        sys.stdout.write(f"  - {message}\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
