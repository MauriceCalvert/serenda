"""Print the activity log as one view: every entry under workflow/completed.d/,
newest first, then the historical completed.md tail.

The log is stored one-file-per-entry (log.py) so parallel branches never conflict
on it; this reader reassembles the single-file VIEW on demand. Entry filenames are
timestamp-led, so a reverse name sort is a newest-first time sort. Archived entries
(cleanup.py -> archive/completed.d/) are not shown here -- read the archive directly.
"""
from __future__ import annotations

import sys
from pathlib import Path

WORKFLOW: Path = Path(__file__).resolve().parent.parent
LOG_DIR: Path = WORKFLOW / "completed.d"
HISTORICAL: Path = WORKFLOW / "completed.md"


def live_entries() -> list[Path]:
    """The live entry files, newest first (name sort == time sort)."""
    return sorted(LOG_DIR.glob("*.md"), reverse=True) if LOG_DIR.is_dir() else []


def render() -> str:
    """The whole log: live entries (newest first), then the historical tail."""
    blocks: list[str] = [p.read_text(encoding="utf-8").strip() for p in live_entries()]
    body: str = "\n\n".join(b for b in blocks if b)
    raw: str = HISTORICAL.read_text(encoding="utf-8").strip() if HISTORICAL.is_file() else ""
    tail: str = raw[len("# Completed"):].strip() if raw.startswith("# Completed") else raw
    parts: list[str] = ["# Completed", body, tail]
    return "\n\n".join(p for p in parts if p) + "\n"


def main() -> None:
    sys.stdout.write(render())


if __name__ == "__main__":
    main()
