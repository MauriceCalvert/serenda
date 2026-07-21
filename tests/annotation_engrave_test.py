"""End-to-end: a composed piece engraved SELF-DESCRIBING (annotation.md S10).

`compose(..., annotate=True)` must write the plan header + boundary marks into
the ``.ly``; the annotated ``.ly`` must still compile. The ``.mxl`` stays the
clean urtext MuseScore imports even under annotate=True -- annotations engrave to
the ``.ly`` only (operator 2026-07-09). No ``.timeline.txt`` sidecar is written
in either mode (operator 2026-07-10: it served no purpose). The two composes are
module-scoped fixtures, so the heavy pipeline runs once per mode.
"""

import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from driver import compose

_BRIEF: dict = {"genre": "invention", "home_key": "C", "seed": 13}
_STEM: str = "invention_C_13"


def _find_lilypond() -> str | None:
    found: str | None = shutil.which("lilypond")
    if found:
        return found
    import glob
    hits: list[str] = sorted(glob.glob(r"C:\Program Files\lilypond-*\bin\lilypond.exe"))
    return hits[-1] if hits else None


@pytest.fixture(scope="module")
def annotated(tmp_path_factory) -> Path:
    out: Path = tmp_path_factory.mktemp("annotated")
    compose(brief_dict=dict(_BRIEF), output_dir=out, humanise_profile=None,
            annotate=True, notation=True)
    return out / _STEM


@pytest.fixture(scope="module")
def plain(tmp_path_factory) -> Path:
    out: Path = tmp_path_factory.mktemp("plain")
    compose(brief_dict=dict(_BRIEF), output_dir=out, humanise_profile=None,
            annotate=False, notation=True)
    return out / _STEM


class CheckAnnotatedEngraving:
    def check_no_timeline_sidecar_is_written(self, annotated, plain) -> None:
        # The operator-timeline sidecar was removed (operator 2026-07-10:
        # ".timeline.txt serves no purpose"); the annotations live in the .ly/PDF.
        # NEITHER the annotated nor the plain engraving writes a .timeline.txt.
        # Falsifiable: the pre-removal annotate=True wrote the sidecar.
        assert annotated.with_suffix(".mxl").exists() and plain.with_suffix(".mxl").exists(), (
            "notation still engraves"
        )
        for stem in (annotated, plain):
            assert not (stem.parent / f"{_STEM}.timeline.txt").exists(), (
                "the .timeline.txt sidecar is suppressed everywhere"
            )

    def check_off_lilypond_has_no_marks(self, plain) -> None:
        ly = plain.with_suffix(".ly").read_text(encoding="utf-8")
        assert "\\mark \\markup" not in ly and "\\left-column" not in ly, (
            "the clean urtext carries no annotation"
        )
        assert "RehearsalMark.self-alignment-X" not in ly, (
            "the urtext has no marks, so no mark-alignment override either"
        )

    def check_lilypond_carries_boundary_marks(self, annotated) -> None:
        # The plan-header dashboard (a top-level \markup \left-column block) was
        # REMOVED 2026-07-18 (it duplicated the .trace, driver_outputs.py /
        # lilypond_writer.py); the annotation now engraves only the running
        # boundary rehearsal marks into the .ly.
        ly = annotated.with_suffix(".ly").read_text(encoding="utf-8")
        assert "\\mark \\markup" in ly, "the boundary rehearsal marks"

    def check_marks_are_left_aligned(self, annotated) -> None:
        ly = annotated.with_suffix(".ly").read_text(encoding="utf-8")
        assert "\\override RehearsalMark.self-alignment-X = #LEFT" in ly, (
            "boundary marks read from the barline rightward, not centred/"
            "right-hung (operator 2026-07-08)"
        )

    def check_musicxml_stays_clean_urtext_under_annotate(self, annotated) -> None:
        # Annotations engrave to the .ly only; the .mxl MuseScore imports carries
        # none of them, even with annotate=True (operator 2026-07-09).
        with zipfile.ZipFile(annotated.with_suffix(".mxl")) as archive:
            name = next(n for n in archive.namelist()
                        if n.endswith(("musicxml", ".xml")) and "META" not in n)
            xml = archive.read(name).decode("utf-8")
        assert "<rehearsal" not in xml, "no boundary marks in the .mxl"
        assert "Occasion invention" not in xml, "no header credit lines in the .mxl"
        assert '<lyric number="2"' not in xml, "no annotation lyric line in the .mxl"

    @pytest.mark.skipif(_find_lilypond() is None, reason="LilyPond not installed")
    def check_annotated_ly_compiles(self, annotated, tmp_path) -> None:
        result = subprocess.run(
            [_find_lilypond(), "-dno-print-pages", "-o", str(tmp_path / "out"),
             str(annotated.with_suffix(".ly"))],
            capture_output=True, text=True, timeout=180,
        )
        assert result.returncode == 0, f"lilypond rejected the annotated score:\n{result.stderr}"
