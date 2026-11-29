"""Checks for the manifest row renderer's selections (tools/dcp/dcp_render_entry.py).

`--stem` renders a finalized row under its own name and refuses a name the manifest does not
carry; `--committed` selects exactly the rows whose demo is committed beside the manifest and
replaces a committed demo family only where a SOUNDING file (.mid/.note/.yaml) moved -- never
on the PDF alone, which Ghostscript re-stamps on every engraving, and never copying the `.ly`
the engraver leaves beside it.
"""
import argparse
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))

from tools.dcp import dcp_render_entry  # noqa: E402  (a tool script, importable package-qualified from the repo root)
import subject_generator.subject_dcp_render as dcp_render  # noqa: E402

_ROWS: dict = {
    "prizes": [{"stem": "prize_C_1_00", "home_mode": "major", "seed": 1}],
    "subjects": [{"stem": "prize_C_1_00", "home_mode": "major", "seed": 1},
                 {"stem": "rank_Am_2_01", "home_mode": "minor", "seed": 2}],
}


def _args(manifest: Path, **kw: object) -> argparse.Namespace:
    base: dict = dict(manifest=manifest, prizes=0, ranked=0, stem=[], committed=False)
    base.update(kw)
    return argparse.Namespace(**base)


def check_stem_selects_the_named_row_under_its_own_name(tmp_path: Path) -> None:
    jobs = dcp_render_entry._select(
        data=_ROWS, args=_args(tmp_path / "subject_prizes.yaml", stem=["rank_Am_2_01"]))
    assert [(s, r["seed"]) for s, r in jobs] == [("rank_Am_2_01", 2)], jobs


def check_stem_refuses_a_name_the_manifest_does_not_carry(tmp_path: Path) -> None:
    """Must-reject: an unknown stem is refused, never silently rendered as nothing."""
    with pytest.raises(AssertionError, match="names no row"):
        dcp_render_entry._select(
            data=_ROWS, args=_args(tmp_path / "subject_prizes.yaml", stem=["prize_G_9_99"]))


def check_committed_selects_only_rows_with_a_committed_demo_once(tmp_path: Path) -> None:
    """A row in both spans is one job; a named row with no committed demo is not selected."""
    (tmp_path / "prize_C_1_00.mid").write_bytes(b"x")
    jobs = dcp_render_entry._select(
        data=_ROWS, args=_args(tmp_path / "subject_prizes.yaml", committed=True))
    assert [s for s, _row in jobs] == ["prize_C_1_00"], jobs


def _fake_render(note: bytes):
    """A render_survivor stand-in: fixed sounding files, a PDF that differs on every call (as
    Ghostscript's does) and the engraver's `.ly`."""
    calls: list[int] = []

    def render(*, row: dict, frame: dict | None, out_dir: Path, stem: str,
               tempo: int) -> list[Path]:
        calls.append(1)
        for sfx, body in ((".mid", b"mid"), (".note", note), (".yaml", b"row"),
                          (".pdf", f"pdf{len(calls)}".encode()), (".ly", b"ly")):
            (out_dir / f"{stem}{sfx}").write_bytes(body)
        return [out_dir / f"{stem}.mid"]
    return render


def _commit(dest: Path, note: bytes) -> None:
    for sfx, body in ((".mid", b"mid"), (".note", note), (".yaml", b"row"), (".pdf", b"old")):
        (dest / f"prize_C_1_00{sfx}").write_bytes(body)


def check_committed_leaves_a_demo_whose_sounding_files_did_not_move(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """Must-reject the PDF as a trigger: identical .mid/.note/.yaml leave every committed file,
    the PDF included, exactly as it was."""
    _commit(tmp_path, note=b"same")
    monkeypatch.setattr(dcp_render, "render_survivor", _fake_render(note=b"same"))
    n = dcp_render_entry._refresh_committed(
        jobs=[("prize_C_1_00", {})], frame=None, dest=tmp_path, tempo=110)
    assert n == 0
    assert (tmp_path / "prize_C_1_00.pdf").read_bytes() == b"old"


def check_committed_replaces_a_moved_demo_without_its_ly(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _commit(tmp_path, note=b"before")
    monkeypatch.setattr(dcp_render, "render_survivor", _fake_render(note=b"after"))
    n = dcp_render_entry._refresh_committed(
        jobs=[("prize_C_1_00", {})], frame=None, dest=tmp_path, tempo=110)
    assert n == 1
    assert (tmp_path / "prize_C_1_00.note").read_bytes() == b"after"
    assert (tmp_path / "prize_C_1_00.pdf").read_bytes() == b"pdf1"
    assert not (tmp_path / "prize_C_1_00.ly").exists()
