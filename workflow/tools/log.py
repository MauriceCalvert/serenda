"""Write a dated activity-log ENTRY as its own file under workflow/completed/.

The activity log is ONE FILE PER ENTRY (a news-fragment layout), not a single
prepended completed.md (the old monolith is retired to workflow/archive/). A shared
prepend-point conflicts on every integration when two parallel branches both log,
and re-threading the head by hand is pure overhead. Each entry is an independent file
``<YYYYMMDD-HHMMSSffffff>_<slug>.md``, so parallel branches never touch the same bytes
-- the log is conflict-free to integrate. Read the whole log with ``completed.cmd``
(workflow/tools/completed.py); ``cleanup.py`` archives old entries.

Usage:
    echo "what I did" | python workflow/tools/log.py "Short title"
    python workflow/tools/log.py "Short title" < entry_body.md
    python workflow/tools/log.py --at "2026-06-22 18:25:00" "Title" < body

The body is read from stdin (multi-line content needs no shell quoting; a leading
UTF-8 BOM from a Windows pipe is stripped). The stamp defaults to now; --at overrides
it for a deterministic test.
"""
from __future__ import annotations

import argparse
import datetime
import re
import sys
from pathlib import Path

EM_DASH: str = chr(0x2014)          # ascii source (CLAUDE.md L026/L019); glyph at runtime
LOG_DIR: Path = Path(__file__).resolve().parent.parent / "completed"
_SLUG_MAX: int = 48


def slug(title: str) -> str:
    """A filesystem-safe kebab slug of the title (ascii, lowercase, bounded)."""
    kebab: str = re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")
    return kebab[:_SLUG_MAX].rstrip("-") or "entry"


def render_entry(title: str, body: str, stamp: str) -> str:
    """The entry block: a level-2 dated header, a blank line, then the body (its
    endings normalised to LF), one trailing newline. One block per file."""
    lines: list[str] = body.strip().replace("\r\n", "\n").replace("\r", "\n").split("\n")
    return "\n".join([f"## {stamp} {EM_DASH} {title}", "", *lines, ""])


def entry_filename(when: datetime.datetime, title: str) -> str:
    """Timestamp-led (so a name sort is a time sort) + slug; microseconds make it
    unique across parallel sessions without any shared counter."""
    return f"{when.strftime('%Y%m%d-%H%M%S%f')}_{slug(title)}.md"


def write_entry(title: str, body: str, when: datetime.datetime, stamp: str,
                log_dir: Path = LOG_DIR) -> Path:
    """Write one entry file (LF, no BOM); returns its path. Never touches any other
    entry, so two branches writing at once cannot conflict."""
    log_dir.mkdir(exist_ok=True)
    path: Path = log_dir / entry_filename(when, title)
    path.write_bytes(render_entry(title, body, stamp).encode("utf-8"))
    return path


def main() -> int:
    parser: argparse.ArgumentParser = argparse.ArgumentParser(
        description="Write a dated activity-log entry file under completed/.")
    parser.add_argument("title", help="the ## header text (quote it)")
    parser.add_argument("--at", default=None, help='stamp override "YYYY-MM-DD HH:MM:SS"')
    args: argparse.Namespace = parser.parse_args()

    title: str = args.title.strip()
    assert title, "entry title must not be empty"
    # Read RAW bytes and decode utf-8-sig: strips a leading BOM regardless of the
    # console encoding a Windows pipe used (text-mode stdin mis-decodes the BOM).
    body: str = sys.stdin.buffer.read().decode("utf-8-sig")
    assert body.strip(), "entry body (stdin) must not be empty -- pipe the text in"
    when: datetime.datetime = (
        datetime.datetime.now() if args.at is None
        else datetime.datetime.strptime(args.at.strip(), "%Y-%m-%d %H:%M:%S"))

    path: Path = write_entry(title, body, when, when.strftime("%Y-%m-%d (%H:%M)"))
    sys.stdout.write(f"logged: {path.name}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
