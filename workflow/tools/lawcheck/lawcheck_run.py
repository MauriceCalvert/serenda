"""Law-checker driver.

Cheap tier (categorical): L001 no-try, L016 no-print, L019 ascii, L022 frozen.
Hard tier (mod): A009 import-direction, A010 no-CLI-under-src, M008 SLOC, L018
init-registry, A001 if-chain dispatch -- per-file. M006 (duplicate basename) is
CROSS-FILE, run over the whole path set after the per-file pass.

CLI tool. Lints the .py files passed as arguments and prints any violations; the
pre-commit hook passes only the staged .py files (changed-files mode), so existing
violations never block a commit and any file you touch must comply.

    python workflow/tools/lawcheck/lawcheck_run.py <file.py> [<file.py> ...]

Exit code 1 if any violation is found, else 0.

Vendored opt-out: a file carrying a top-level `# lawcheck: vendored` comment is
skipped by every checker (per-file and the M006 cross-file scan). It is reserved
for code copied verbatim from a sibling tree (barok/BarokV4/andante) whose own
conventions predate serenda's laws -- the laws are not retroactive over borrowed
code. Serenda-authored code may NOT use it: fix the code instead.
"""
import sys
from pathlib import Path

import check_a001
import check_a009
import check_a010
import check_ascii_only
import check_frozen_dataclass
import check_l018
import check_l025
import check_m006
import check_m008
import check_no_print
import check_no_try
from violation import Violation

# Per-file checkers: each is check(*, path, source) -> list[Violation].
#
# THIS TUPLE IS THE WIRING, and a checker missing from it is silent rather than absent --
# which is worse, because the module exists and reads as coverage. `check_l025` was written
# for #0229, rejects the exact function it was built against, and sat here unwired: every
# lawcheck run since reported clean on a nine-line violation of all four of L025's clauses.
# `lawcheck_test.check_every_per_file_checker_is_wired` now derives the expected set from the
# directory, so a checker cannot be written and forgotten again.
_CHECKERS = (
    check_no_try.check,
    check_no_print.check,
    check_ascii_only.check,
    check_frozen_dataclass.check,
    check_a009.check,
    check_a010.check,
    check_m008.check,
    check_l018.check,
    check_l025.check,
    check_a001.check,
)

# A file bearing this as a top-level comment opts out of every checker. Reserved
# for code copied verbatim from a sibling tree whose conventions predate serenda's
# laws; serenda-authored code must comply instead of marking itself vendored.
_VENDORED_MARKER = "# lawcheck: vendored"


def is_vendored(*, source: str) -> bool:
    """True if any comment line is exactly the vendored marker (leading only).

    Match is anchored to a comment line's start, so a mention of the marker inside
    a string or docstring (e.g. this module, or a test fixture) never self-exempts.
    """
    for line in source.splitlines():
        if line.strip().startswith(_VENDORED_MARKER):
            return True
    return False


def lint_source(*, path: str, source: str) -> list[Violation]:
    """Run every per-file checker against one source string (none if vendored)."""
    if is_vendored(source=source):
        return []
    out: list[Violation] = []
    for checker in _CHECKERS:
        out.extend(checker(path=path, source=source))
    return out


def lint_paths(*, paths: list[str]) -> list[Violation]:
    """Lint each governed .py path (per-file), then the cross-file M006 basename
    scan over the governed set; non-.py and vendored files are skipped."""
    py_paths: list[str] = [raw for raw in paths if raw.endswith(".py")]
    out: list[Violation] = []
    governed: list[str] = []
    for raw in py_paths:
        source = Path(raw).read_text(encoding="utf-8")
        if is_vendored(source=source):
            continue
        governed.append(raw)
        out.extend(lint_source(path=raw, source=source))
    out.extend(check_m006.check_paths(paths=governed))
    return out


if __name__ == "__main__":
    # An L019 violation QUOTES the offending characters, so the report is non-ASCII by
    # construction -- and this runs from a pre-commit hook on a cp1252 console, where
    # printing it raised UnicodeEncodeError and killed the checker mid-report. The commit
    # was then blocked by a crash rather than by a verdict, with the remaining files
    # never linted. Replace what the console cannot encode; never fail while reporting.
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    violations = lint_paths(paths=sys.argv[1:])
    for v in violations:
        print(v.format())
    sys.exit(1 if violations else 0)
