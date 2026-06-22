"""Prepend a dated entry to workflow/completed.md without churning line endings.

The activity log is append-only and newest-first. Hand-editing its head is
fragile: the file silently flips LF<->CRLF whenever a tool rewrites it whole in
Windows text mode, and the next exact-match edit then fails to match. This
writer reads the file as bytes, preserves its existing newline convention,
inserts the entry directly under the '# Completed' title, and copies the rest
of the file verbatim -- so nothing below the new entry is ever rewritten.

Usage:
    echo "what I did" | python workflow/tools/log.py "Short title"
    python workflow/tools/log.py "Short title" < entry_body.md
    python workflow/tools/log.py --at "2026-06-22 18:25" "Title" < body

The body is read from stdin (so arbitrary multi-line content needs no shell
quoting). The stamp defaults to now; --at overrides it (the test pins it for a
deterministic check).
"""
from __future__ import annotations

import argparse
import datetime
import sys
from pathlib import Path

TITLE: str = "# Completed"
EM_DASH: str = "—"
COMPLETED_MD: Path = Path(__file__).resolve().parent.parent / "completed.md"


def detect_eol(text: str) -> str:
    """The file's newline convention: CRLF if any CRLF is present, else LF."""
    return "\r\n" if "\r\n" in text else "\n"


def _reflow(body: str, eol: str) -> str:
    """Re-end every line of *body* with the file's own EOL (no mixed endings)."""
    lines: list[str] = body.replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return eol.join(lines)


def render_entry(title: str, body: str, stamp: str, eol: str) -> str:
    """The entry block: a level-2 header, a blank line, the body, then a blank
    line separating it from the entry below."""
    header: str = f"## {stamp} {EM_DASH} {title}"
    return eol.join((header, "", _reflow(body.strip(), eol), "", ""))


def prepend(text: str, title: str, body: str, stamp: str) -> str:
    """Insert a new entry directly under the title; the tail is copied verbatim
    so its bytes (and its EOL) are never disturbed."""
    eol: str = detect_eol(text)
    prefix: str = TITLE + eol + eol
    assert text.startswith(prefix), (
        f"{COMPLETED_MD.name} must start with {TITLE!r} then a blank line; "
        f"found {text[:40]!r}. The log head is the one fixed anchor -- do not "
        f"reorder it."
    )
    entry: str = render_entry(title=title, body=body, stamp=stamp, eol=eol)
    return prefix + entry + text[len(prefix):]


def main() -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Prepend a dated entry to completed.md (newline-safe).",
    )
    parser.add_argument("title", help="the ## header text (quote it)")
    parser.add_argument("--at", default=None, help='stamp override "YYYY-MM-DD HH:MM"')
    parser.add_argument(
        "--file", default=None, help="target log file (default: completed.md)",
    )
    args: argparse.Namespace = parser.parse_args()

    title: str = args.title.strip()
    assert title, "entry title must not be empty"

    body: str = sys.stdin.read()
    assert body.strip(), "entry body (stdin) must not be empty -- pipe the text in"

    if args.at is None:
        stamp: str = datetime.datetime.now().strftime("%Y-%m-%d (%H:%M)")
    else:
        stamp = args.at.strip()
    assert stamp, "stamp must not be empty"

    target: Path = Path(args.file) if args.file else COMPLETED_MD
    assert target.exists(), f"log file not found: {target}"

    original: str = target.read_bytes().decode("utf-8")
    updated: str = prepend(text=original, title=title, body=body, stamp=stamp)
    target.write_bytes(updated.encode("utf-8"))
    # Stamp only on stdout (ASCII) -- never echo the title, which may carry
    # characters the Windows console (cp1252) cannot encode.
    print(f"logged: {stamp}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
