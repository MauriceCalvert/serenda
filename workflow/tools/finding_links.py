"""Check that every markdown link to a finding file resolves.

cleanup.py moves a closed finding into findings/archive/, which silently breaks
any document that linked to it by PATH. Nothing caught that: the 2026-08-02
sweep found two links (workflow/baselines/README.md -> #0023, #0026) that had
been dead since an earlier sweep, and was about to add three more.

FindingStore reads both directories, so #id references, id-uniqueness and
blocked_by integrity survive the move untouched -- it is only the markdown link
that dies (doc drift is a defect).

NOT YET WIRED INTO validate.py -- see #0266. Wiring it means editing validate.py,
which is lawcheck-red on two violations that predate this checker, so the wiring
is a separate operator-ruled change. Until then run it directly, and always after
cleanup.py:

    python workflow/tools/finding_links.py

Note the standing exposure this does NOT remove: every doc link to an OPEN
finding is a future breakage, because closing it archives the file. The checker
turns that from silent into loud; it does not stop it happening.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

REPO_ROOT: Path = Path(__file__).resolve().parents[2]
# A markdown link whose target path contains a findings/ segment and ends .md.
LINK_RE: re.Pattern[str] = re.compile(r"\]\(([^)\s]*findings/[^)\s]+\.md)\)")
SKIP_DIRS: frozenset[str] = frozenset({".git", ".venv", "node_modules"})
FINDINGS_PARTS: tuple[str, str] = ("workflow", "findings")


def _markdown_files(root: Path) -> list[Path]:
    """Every markdown file under root, skipping vendored and virtualenv trees."""
    return sorted(p for p in root.rglob("*.md") if SKIP_DIRS.isdisjoint(p.parts))


def _whereabouts(root: Path, filename: str) -> str:
    """Where a finding of this filename actually lives, phrased for the fix."""
    hits: list[Path] = sorted(root.joinpath(*FINDINGS_PARTS).rglob(filename))
    if not hits:
        return "no file of that name exists under workflow/findings/ at all"
    return str(hits[0].relative_to(root)).replace("\\", "/")


def broken_finding_links(root: Path = REPO_ROOT) -> list[str]:
    """Return one message per markdown finding-link that does not resolve.

    A link is resolved relative to the directory of the file containing it,
    which is how a markdown renderer resolves it.
    """
    assert root.is_dir(), (
        f"no repo root at {root} -- finding_links resolves paths relative to "
        f"workflow/tools/, so run it from inside the serenda repo."
    )
    errors: list[str] = []
    for markdown in _markdown_files(root):
        text: str = markdown.read_text(encoding="utf-8", errors="replace")
        relative: str = str(markdown.relative_to(root)).replace("\\", "/")
        for lineno, line in enumerate(text.splitlines(), 1):
            for target in LINK_RE.findall(line):
                if (markdown.parent / target).exists():
                    continue
                errors.append(
                    f"{relative}:{lineno}: dead finding link {target} "
                    f"-- now at {_whereabouts(root, Path(target).name)}"
                )
    return errors


def main() -> int:
    """Report dead finding links; return 1 if any, else 0 (L016: not print)."""
    errors: list[str] = broken_finding_links()
    if not errors:
        sys.stdout.write("OK: every finding link resolves\n")
        return 0
    sys.stdout.write(f"FAIL: {len(errors)} dead finding link(s)\n")
    for message in errors:
        sys.stdout.write(f"  - {message}\n")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
