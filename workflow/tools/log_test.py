"""Falsifiable checks for the completed.md log writer.

The writer's whole point is to NOT churn line endings, so the checks assert it
(a) inserts newest-first under the title, (b) leaves the tail byte-verbatim,
(c) matches the file's own EOL on both LF and CRLF files, and (d) refuses a file
whose head is not the '# Completed' anchor.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import log  # noqa: E402

LF_FILE: str = "# Completed\n\n## 2026-06-01 (09:00) — older entry\n\nold body\n\n"
CRLF_FILE: str = LF_FILE.replace("\n", "\r\n")


def _has_no_lone_lf(text: str) -> bool:
    """True iff every LF in *text* is part of a CRLF (i.e. genuinely CRLF)."""
    return "\n" not in text.replace("\r\n", "")


def check_prepends_under_title() -> None:
    out: str = log.prepend(LF_FILE, title="new work", body="did a thing", stamp="2026-06-22 (18:25)")
    assert out.startswith("# Completed\n\n## 2026-06-22 (18:25) — new work\n")
    # newest is above the older entry
    assert out.index("new work") < out.index("older entry")


def check_tail_is_byte_verbatim() -> None:
    """Everything from the previous head entry onward is untouched."""
    out: str = log.prepend(LF_FILE, title="x", body="y", stamp="2026-06-22 (18:25)")
    old_first_entry: str = "## 2026-06-01 (09:00) — older entry\n\nold body\n\n"
    assert out.endswith(old_first_entry)


def check_preserves_lf() -> None:
    out: str = log.prepend(LF_FILE, title="x", body="y", stamp="2026-06-22 (18:25)")
    assert "\r" not in out


def check_preserves_crlf() -> None:
    out: str = log.prepend(CRLF_FILE, title="x", body="y", stamp="2026-06-22 (18:25)")
    assert out.startswith("# Completed\r\n\r\n## 2026-06-22 (18:25) — x\r\n")
    assert _has_no_lone_lf(out)
    assert out.endswith("## 2026-06-01 (09:00) — older entry\r\n\r\nold body\r\n\r\n")


def check_multiline_body_reflows_to_file_eol() -> None:
    """A body pasted with LF endings must adopt the CRLF file's convention."""
    out: str = log.prepend(CRLF_FILE, title="t", body="line one\nline two", stamp="s")
    assert "line one\r\nline two" in out
    assert _has_no_lone_lf(out)


def check_rejects_non_anchor_head() -> None:
    with pytest.raises(AssertionError):
        log.prepend("# Something Else\n\nbody\n", title="t", body="b", stamp="s")
