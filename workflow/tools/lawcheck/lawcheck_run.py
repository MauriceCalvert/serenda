"""Law-checker driver (cheap tier: L001, L016, L019, L022).

CLI tool. Lints the .py files passed as arguments and prints any violations; the
pre-commit hook passes only the staged .py files (changed-files mode), so existing
violations never block a commit and any file you touch must comply.

    python workflow/tools/lawcheck/lawcheck_run.py <file.py> [<file.py> ...]

Exit code 1 if any violation is found, else 0.
"""
import sys
from pathlib import Path

import check_ascii_only
import check_frozen_dataclass
import check_no_print
import check_no_try
from violation import Violation

_CHECKERS = (
    check_no_try.check,
    check_no_print.check,
    check_ascii_only.check,
    check_frozen_dataclass.check,
)


def lint_source(*, path: str, source: str) -> list[Violation]:
    """Run every cheap-tier checker against one source string."""
    out: list[Violation] = []
    for checker in _CHECKERS:
        out.extend(checker(path=path, source=source))
    return out


def lint_paths(*, paths: list[str]) -> list[Violation]:
    """Lint each .py path; non-.py paths are skipped."""
    out: list[Violation] = []
    for raw in paths:
        if not raw.endswith(".py"):
            continue
        source = Path(raw).read_text(encoding="utf-8")
        out.extend(lint_source(path=raw, source=source))
    return out


if __name__ == "__main__":
    violations = lint_paths(paths=sys.argv[1:])
    for v in violations:
        print(v.format())
    sys.exit(1 if violations else 0)
