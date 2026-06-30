"""Law-checker driver.

Cheap tier (categorical): L001 no-try, L016 no-print, L019 ascii, L022 frozen.
Hard tier (mod): A009 import-direction, M008 SLOC, L018 init-registry, A001
if-chain dispatch -- per-file. M006 (duplicate basename) is CROSS-FILE, run over
the whole path set after the per-file pass.

CLI tool. Lints the .py files passed as arguments and prints any violations; the
pre-commit hook passes only the staged .py files (changed-files mode), so existing
violations never block a commit and any file you touch must comply.

    python workflow/tools/lawcheck/lawcheck_run.py <file.py> [<file.py> ...]

Exit code 1 if any violation is found, else 0.
"""
import sys
from pathlib import Path

import check_a001
import check_a009
import check_ascii_only
import check_frozen_dataclass
import check_l018
import check_m006
import check_m008
import check_no_print
import check_no_try
from violation import Violation

# Per-file checkers: each is check(*, path, source) -> list[Violation].
_CHECKERS = (
    check_no_try.check,
    check_no_print.check,
    check_ascii_only.check,
    check_frozen_dataclass.check,
    check_a009.check,
    check_m008.check,
    check_l018.check,
    check_a001.check,
)


def lint_source(*, path: str, source: str) -> list[Violation]:
    """Run every per-file checker against one source string."""
    out: list[Violation] = []
    for checker in _CHECKERS:
        out.extend(checker(path=path, source=source))
    return out


def lint_paths(*, paths: list[str]) -> list[Violation]:
    """Lint each .py path (per-file), then the cross-file M006 basename scan over
    the whole .py set; non-.py paths are skipped."""
    py_paths: list[str] = [raw for raw in paths if raw.endswith(".py")]
    out: list[Violation] = []
    for raw in py_paths:
        source = Path(raw).read_text(encoding="utf-8")
        out.extend(lint_source(path=raw, source=source))
    out.extend(check_m006.check_paths(paths=py_paths))
    return out


if __name__ == "__main__":
    violations = lint_paths(paths=sys.argv[1:])
    for v in violations:
        print(v.format())
    sys.exit(1 if violations else 0)
