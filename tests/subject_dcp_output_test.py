"""Tests for the DCP per-survivor output family (subject_dcp_output).

clean_output_dir must clear a prior sweep's ENTIRE footprint -- both stem families
(prize_/subject_) and the manifests that share the subject_ prefix -- while leaving any
unrelated file untouched, so a smaller re-run cannot leave orphaned files that make
the directory misrepresent the result.
"""
from pathlib import Path

from subject_generator.subject_dcp_frame import ALL_MANIFEST, PRIZES_MANIFEST
from subject_generator.subject_dcp_output import (
    PRIZE_STEM_PREFIX,
    SUBJECT_STEM_PREFIX,
    clean_output_dir,
)


def check_clean_output_dir_clears_both_stem_families_and_the_manifest(tmp_path: Path) -> None:
    for name in (
        f"{PRIZE_STEM_PREFIX}_C_0_00.mid", f"{PRIZE_STEM_PREFIX}_C_0_00.yaml",
        f"{PRIZE_STEM_PREFIX}_Cm_1_07.pdf", f"{SUBJECT_STEM_PREFIX}_C_0_12.note",
        PRIZES_MANIFEST, ALL_MANIFEST,
    ):
        (tmp_path / name).write_text("stale", encoding="ascii")

    clean_output_dir(out=tmp_path)

    assert not list(tmp_path.glob(f"{PRIZE_STEM_PREFIX}_*")), "prize_ files survived the clean"
    assert not list(tmp_path.glob(f"{SUBJECT_STEM_PREFIX}_*")), "subject_ files survived the clean"
    assert not (tmp_path / PRIZES_MANIFEST).exists(), "the curated manifest survived the clean"
    assert not (tmp_path / ALL_MANIFEST).exists(), "the complete manifest survived the clean"


def check_clean_output_dir_leaves_unrelated_files(tmp_path: Path) -> None:
    keep = tmp_path / "notes.txt"
    keep.write_text("keep me", encoding="ascii")
    (tmp_path / f"{PRIZE_STEM_PREFIX}_C_0_00.mid").write_text("stale", encoding="ascii")

    clean_output_dir(out=tmp_path)

    assert keep.exists(), "clean_output_dir deleted an unrelated file"
    assert not list(tmp_path.glob(f"{PRIZE_STEM_PREFIX}_*")), "the stale prize file survived"
