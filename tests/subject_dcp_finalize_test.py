"""Tests for finalizing a killed-run DCP manifest (subject_dcp_finalize).

A killed sweep leaves a manifest with `stem: null` rows and no demo files. Finalizing
must render the PRIZE demos with canonical `prize_<key>_<seed>_<NN>` stems, stamp those
stems into the prize span ONLY (the subjects span and the header untouched), and rewrite
`_readme.csv` so its `name` column matches the rendered files -- all from the manifest,
no re-solve. The stamp refuses a count mismatch (a partly-finalized manifest).
"""
import csv
from pathlib import Path

import pytest
import yaml

from subject_generator.subject_dcp_finalize import (
    finalize_manifest, _stamp_prize_stems,
)
from subject_generator.subject_dcp_frame import PRIZES_MANIFEST
from subject_generator.subject_dcp_output import write_top_n
from subject_generator.subject_dcp_readme import README_CSV_NAME
from subject_generator.subject_dcp_render import result_from_survivor
from subject_generator.subject_dcp_report import write_dcp_manifest

_FRAME: dict = {"metre": [4, 4], "bars": 2, "harmonic_rhythm": "bar"}


def _prize_row(**over) -> dict:
    """A row that reconstructs to a GRAIL result (invertible at 10 & 12, strettable vs
    both self and inversion) -- is_prize is True."""
    base = dict(
        seed=42, home_mode="major",
        subject_degrees=[1, 5, 4, 3, 2, 1, 7, 1], subject_durations=["1/4"] * 8,
        subject_pitch_levels=[0, -3, -4, -5, -6, -7, -8, -7],
        cs_degrees=[3, 2, 1, 7, 6, 5, 4, 3], cs_durations=["1/4"] * 8,
        cs_pitch_levels=[0, -1, -2, -3, -4, -5, -6, -7],
        kopfmotiv_notes=5, harmonic_skeleton=["I", "V"],
        invertible_at=[10, 12],
        inversion_shifts=[{"distance": 10, "diatonic_shift": 16},
                          {"distance": 12, "diatonic_shift": 11}],
        stretto_offsets=[{"offset": "1/4", "overlap": 0.75, "quality": 0.8}],
        inversion_stretto_offsets=[{"offset": "3/8", "overlap": 0.62, "quality": 0.6}],
    )
    base.update(over)
    return base


def _plain_row(**over) -> dict:
    """A non-prize: invertible at the octave only, no stretto -- is_prize False."""
    return _prize_row(
        seed=43, invertible_at=[8],
        inversion_shifts=[{"distance": 8, "diatonic_shift": 14}],
        stretto_offsets=[], inversion_stretto_offsets=[], **over)


def _named_manifest(tmp_path: Path, rows: list[dict], stems: list[str]) -> Path:
    """Write a manifest whose survivors carry *stems* ("" = null), through the sweep's own
    writer. Returns the manifest path."""
    results = [result_from_survivor(row=r, frame=_FRAME) for r in rows]
    path: Path = tmp_path / PRIZES_MANIFEST
    write_dcp_manifest(
        results=results, stems=stems,
        completed_units=[("major", 1, int(r["seed"])) for r in rows],
        pairs_collected=100, path=path,
        subject_source={"product": "complex", "archetype": "mixed", "rhythm_source": "inventions"},
        skeletons_enumerated=1, list_limit=0, frame=_FRAME,
    )
    return path


def _killed_manifest(tmp_path: Path, rows: list[dict]) -> Path:
    """Write a realistic KILLED manifest: every survivor stem null, as subject_dcp_run's
    incremental rewrite emits it (stems=[""]). Returns the manifest path."""
    return _named_manifest(tmp_path, rows, stems=[""] * len(rows))


def check_finalize_renders_prizes_and_names_every_row(tmp_path: Path) -> None:
    """The prize demo family is rendered with a `prize_` stem and stamped into the prize span,
    and EVERY subjects row is named by its rank -- the prize's ranked copy with the same
    `prize_` name, the plain row with a `subject_` name -- without rendering the plain row
    (operator ruling 2026-09-15: every library row is named)."""
    path: Path = _killed_manifest(tmp_path, [_prize_row(), _plain_row()])

    count: int = finalize_manifest(manifest_path=path, tempo=110)

    assert count == 1
    for suffix in (".mid", ".note", ".yaml"):
        demo: Path = tmp_path / f"prize_C_42_00{suffix}"
        assert demo.exists() and demo.stat().st_size > 0, demo
    assert not (tmp_path / "subject_C_43_01.mid").exists(), "naming a row must not render it"
    manifest: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    assert manifest["prizes"][0]["stem"] == "prize_C_42_00"
    assert [row["stem"] for row in manifest["subjects"]] == ["prize_C_42_00", "subject_C_43_01"]


def check_finalize_names_a_finalized_frame_without_rendering(tmp_path: Path) -> None:
    """A frame promoted before the ruling -- prizes named and rendered, every other row null --
    is only NAMED: nothing is re-rendered and the prize names stand."""
    path: Path = _named_manifest(
        tmp_path, [_prize_row(), _plain_row()], stems=["prize_C_42_00", ""])

    count: int = finalize_manifest(manifest_path=path, tempo=110)

    assert count == 0
    assert not list(tmp_path.glob("*.mid")), "a finalized prize span must not be re-rendered"
    manifest: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    assert manifest["prizes"][0]["stem"] == "prize_C_42_00"
    assert [row["stem"] for row in manifest["subjects"]] == ["prize_C_42_00", "subject_C_43_01"]


def check_finalize_refuses_a_name_that_disagrees_with_its_rank(tmp_path: Path) -> None:
    """FALSIFIABLE: a named row whose name is not its rank's is refused -- positional naming
    would mislabel a span that is not the ranking's top in order."""
    path: Path = _named_manifest(
        tmp_path, [_prize_row(), _plain_row()], stems=["prize_C_42_00", "subject_C_43_07"])
    with pytest.raises(AssertionError, match="disagrees with its rank"):
        finalize_manifest(manifest_path=path, tempo=110)


def check_write_top_n_names_every_survivor_but_renders_only_prizes(tmp_path: Path) -> None:
    """The sweep's final write NAMES every ranked survivor and renders only the top-n plus the
    prizes -- so no promoted row is ever null (operator ruling 2026-09-15)."""
    results = [result_from_survivor(row=r, frame=_FRAME) for r in (_prize_row(), _plain_row())]
    stems: list[str] = write_top_n(ranked=results, n=0, out=tmp_path, tempo=110)
    assert stems == ["prize_C_42_00", "subject_C_43_01"]
    assert (tmp_path / "prize_C_42_00.mid").exists()
    assert not (tmp_path / "subject_C_43_01.mid").exists()


def check_finalize_writes_a_matching_readme(tmp_path: Path) -> None:
    """The regenerated `_readme.csv` names every stamped row, and its prize names the rendered prize file exactly."""
    path: Path = _killed_manifest(tmp_path, [_prize_row(), _plain_row()])

    finalize_manifest(manifest_path=path, tempo=110)

    with (tmp_path / README_CSV_NAME).open(encoding="utf-8", newline="") as fh:
        rows: list[dict] = list(csv.DictReader(fh))
    prizes: list[str] = [r["name"] for r in rows if r["prize"] == "1"]
    assert prizes == ["prize_C_42_00"]
    assert (tmp_path / f"{prizes[0]}.mid").exists()
    assert all(r["name"].startswith(("prize_", "subject_")) for r in rows), rows


def check_finalize_preserves_the_header_tallies(tmp_path: Path) -> None:
    """Only the prize stems change; the capability tallies and frame are byte-preserved."""
    path: Path = _killed_manifest(tmp_path, [_prize_row(), _plain_row()])
    before: dict = yaml.safe_load(path.read_text(encoding="ascii"))

    finalize_manifest(manifest_path=path, tempo=110)

    after: dict = yaml.safe_load(path.read_text(encoding="ascii"))
    for key in ("frame", "pairs_collected", "invertible_subjects",
                "prize_count", "listed_in_manifest"):
        assert after[key] == before[key], key


def check_finalize_rejects_a_prizeless_manifest(tmp_path: Path) -> None:
    """FALSIFIABLE: a manifest with an empty grail stratum has nothing to finalize."""
    path: Path = _killed_manifest(tmp_path, [_plain_row()])
    with pytest.raises(AssertionError, match="no prizes"):
        finalize_manifest(manifest_path=path, tempo=110)


def check_stamp_rejects_a_count_mismatch() -> None:
    """FALSIFIABLE: more null stem rows than rendered stems refuses to stamp (guards a
    partly-finalized or malformed manifest)."""
    text: str = (
        "header: x\n"
        "prizes:\n"
        "  - stem: null\n"
        "    seed: 1\n"
        "  - stem: null\n"
        "    seed: 2\n"
        "subjects: []\n"
    )
    with pytest.raises(AssertionError, match="refusing to stamp"):
        _stamp_prize_stems(text=text, stems=["prize_C_1_00"])


def check_stamp_leaves_the_subjects_span_untouched() -> None:
    """A `stem: null` in the subjects span is never stamped -- only the prize span is."""
    text: str = (
        "prizes:\n"
        "  - stem: null\n"
        "    seed: 1\n"
        "subjects:\n"
        "  - stem: null\n"
        "    seed: 1\n"
    )
    out: str = _stamp_prize_stems(text=text, stems=["prize_C_1_00"])
    assert "prizes:\n  - stem: prize_C_1_00\n" in out
    assert out.endswith("subjects:\n  - stem: null\n    seed: 1\n")
