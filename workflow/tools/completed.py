"""Print the activity log as one view: every entry under workflow/completed/,
newest first.

The log is stored one-file-per-entry (log.py) so parallel branches never conflict
on it; this reader reassembles the single-file VIEW on demand. Entry filenames are
timestamp-led, so a reverse name sort is a newest-first time sort. The pre-cutover
monolith (completed.md) and older archived entries are retired under
workflow/archive/ (cleanup.py -> archive/completed/) -- read the archive directly.
"""
from __future__ import annotations

import sys
from pathlib import Path

WORKFLOW: Path = Path(__file__).resolve().parent.parent
LOG_DIR: Path = WORKFLOW / "completed"


def live_entries() -> list[Path]:
    """The live entry files, newest first (name sort == time sort)."""
    return sorted(LOG_DIR.glob("*.md"), reverse=True) if LOG_DIR.is_dir() else []


def render() -> str:
    """The whole live log: every entry, newest first."""
    blocks: list[str] = [p.read_text(encoding="utf-8").strip() for p in live_entries()]
    body: str = "\n\n".join(b for b in blocks if b)
    parts: list[str] = ["# Completed", body]
    return "\n\n".join(p for p in parts if p) + "\n"


def main() -> None:
    # The log carries non-ASCII (the engraved glyphs, set symbols): a console whose stdout is not UTF-8 (cp1252 on a
    # Windows tool shell) cannot encode them, so the view is written as UTF-8 wherever it goes.
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdout.write(render())


if __name__ == "__main__":
    main()
