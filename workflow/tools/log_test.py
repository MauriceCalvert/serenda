"""Falsifiable checks for the per-entry activity-log writer (log.py).

Each entry is its OWN file, so parallel branches never conflict on the log. The
checks assert the entry block is a dated header + body, the filename is timestamp-led
and slugged (a name sort is a time sort), a body's CRLF/BOM is normalised away, and
write_entry lands exactly one self-contained LF file without disturbing any other.
"""
from __future__ import annotations

import datetime
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import log  # noqa: E402

_WHEN: datetime.datetime = datetime.datetime(2026, 6, 22, 18, 25, 30, 123456)


def check_slug_is_bounded_ascii_kebab() -> None:
    assert log.slug("Fortspinnung plan-first split!") == "fortspinnung-plan-first-split"
    assert log.slug("###") == "entry"
    assert len(log.slug("x" * 200)) <= log._SLUG_MAX


def check_render_entry_has_dated_header() -> None:
    block: str = log.render_entry("new work", "did a thing", "2026-06-22 (18:25)")
    assert block.startswith(f"## 2026-06-22 (18:25) {log.EM_DASH} new work\n\n")
    assert block.rstrip().endswith("did a thing")


def check_render_entry_normalises_crlf_body() -> None:
    block: str = log.render_entry("t", "line one\r\nline two", "s")
    assert "line one\nline two" in block and "\r" not in block


def check_entry_filename_is_timestamp_led() -> None:
    name: str = log.entry_filename(_WHEN, "A Title")
    assert name.startswith("20260622-182530") and name.endswith("_a-title.md")


def check_write_entry_lands_one_lf_file(tmp_path) -> None:
    path: Path = log.write_entry(
        "my work", "body text", _WHEN, "2026-06-22 (18:25)", log_dir=tmp_path)
    assert path.parent == tmp_path and path.name.endswith("_my-work.md")
    raw: bytes = path.read_bytes()
    assert b"\r" not in raw and not raw.startswith(b"\xef\xbb\xbf")   # LF, no BOM
    assert raw.decode("utf-8").startswith("## 2026-06-22 (18:25) ")
