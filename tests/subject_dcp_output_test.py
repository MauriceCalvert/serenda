"""Tests for the DCP per-survivor output family (subject_dcp_output).

clean_output_dir must clear a prior sweep's ENTIRE footprint -- both stem families
(prize_/dcp_) and the manifest that shares the dcp_ prefix -- while leaving any
unrelated file untouched, so a smaller re-run cannot leave orphaned files that make
the directory misrepresent the result. The streamed-prize safety net writes a grail's
demo family to a SUBDIR the instant its unit lands (a raw, un-deduped per-unit dump),
and clears as a unit per sweep.
"""
from pathlib import Path

from subject_generator.subject_dcp_frame import MANIFEST_NAME
from subject_generator.subject_dcp_output import (
    DCP_STEM_PREFIX,
    PRIZE_STEM_PREFIX,
    STREAM_DIRNAME,
    clean_output_dir,
    clean_stream_dir,
    stream_unit_prizes,
)
from subject_generator.subject_dcp_render import result_from_survivor

_FRAME: dict = {"metre": [4, 4], "bars": 2, "harmonic_rhythm": "bar"}


def _prize_row(**over) -> dict:
    """A row that reconstructs to a GRAIL result (invertible at 10 & 12, strettable vs
    both self and inversion) -- is_prize is True, so the safety net renders it."""
    base = dict(
        seed=42, home_key="C",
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


def _prize_result():
    return result_from_survivor(row=_prize_row(), frame=_FRAME)


def _plain_result():
    """A non-prize: invertible at the octave only, no stretto -- is_prize False."""
    return result_from_survivor(
        row=_prize_row(seed=43, invertible_at=[8],
                       inversion_shifts=[{"distance": 8, "diatonic_shift": 14}],
                       stretto_offsets=[], inversion_stretto_offsets=[]),
        frame=_FRAME,
    )


def check_clean_output_dir_clears_both_stem_families_and_the_manifest(tmp_path: Path) -> None:
    for name in (
        f"{PRIZE_STEM_PREFIX}_C_0_00.mid", f"{PRIZE_STEM_PREFIX}_C_0_00.yaml",
        f"{PRIZE_STEM_PREFIX}_Cm_1_07.pdf", f"{DCP_STEM_PREFIX}_C_0_12.note",
        MANIFEST_NAME,
    ):
        (tmp_path / name).write_text("stale", encoding="ascii")

    clean_output_dir(out=tmp_path)

    assert not list(tmp_path.glob(f"{PRIZE_STEM_PREFIX}_*")), "prize_ files survived the clean"
    assert not list(tmp_path.glob(f"{DCP_STEM_PREFIX}_*")), "dcp_ files survived the clean"
    assert not (tmp_path / MANIFEST_NAME).exists(), "the manifest survived the clean"


def check_clean_output_dir_leaves_unrelated_files(tmp_path: Path) -> None:
    keep = tmp_path / "notes.txt"
    keep.write_text("keep me", encoding="ascii")
    (tmp_path / f"{PRIZE_STEM_PREFIX}_C_0_00.mid").write_text("stale", encoding="ascii")

    clean_output_dir(out=tmp_path)

    assert keep.exists(), "clean_output_dir deleted an unrelated file"
    assert not list(tmp_path.glob(f"{PRIZE_STEM_PREFIX}_*")), "the stale prize file survived"


def check_stream_writes_only_the_grail_family(tmp_path: Path) -> None:
    """The safety net renders the full demo family for a grail and NOTHING for the
    octave-only survivor sharing the unit."""
    n: int = stream_unit_prizes(
        results=[_plain_result(), _prize_result()], out=tmp_path, tempo=110)
    assert n == 1, "only the grail is streamed, not the octave-only survivor"
    stream_dir: Path = tmp_path / STREAM_DIRNAME
    for suffix in (".mid", ".note", ".yaml"):
        p: Path = stream_dir / f"stream_C_42_00{suffix}"
        assert p.exists() and p.stat().st_size > 0, p
    assert not list(stream_dir.glob("stream_C_43_*")), "a non-prize was streamed"


def check_stream_indexes_multiple_prizes_within_a_unit(tmp_path: Path) -> None:
    """Two grails from one unit get distinct within-unit indices, so neither
    overwrites the other (the index is completion-order-independent)."""
    n: int = stream_unit_prizes(
        results=[_prize_result(), _prize_result()], out=tmp_path, tempo=110)
    assert n == 2
    stems: set = {p.stem for p in (tmp_path / STREAM_DIRNAME).glob("stream_*.mid")}
    assert stems == {"stream_C_42_00", "stream_C_42_01"}, stems


def check_stream_is_silent_without_a_grail(tmp_path: Path) -> None:
    """A unit with no grail writes nothing and creates no subdir."""
    n: int = stream_unit_prizes(results=[_plain_result()], out=tmp_path, tempo=110)
    assert n == 0
    assert not (tmp_path / STREAM_DIRNAME).exists()


def check_clean_stream_dir_clears_the_net(tmp_path: Path) -> None:
    stream_dir: Path = tmp_path / STREAM_DIRNAME
    stream_dir.mkdir()
    (stream_dir / "stream_C_1_00.mid").write_text("stale", encoding="ascii")
    clean_stream_dir(tmp_path)
    assert not list(stream_dir.glob("*")), "the safety net was not cleared"


def check_clean_stream_dir_tolerates_absent_subdir(tmp_path: Path) -> None:
    """FALSIFIABLE-adjacent: clearing a net that was never written must not raise."""
    clean_stream_dir(tmp_path)
