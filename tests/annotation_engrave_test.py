"""End-to-end: a composed piece engraved SELF-DESCRIBING (annotation.md S10).

`compose(..., annotate=True)` must write the boundary marks into the ``.ly`` (which must still
compile) AND overlay the analysis in the ``.mxl`` as ``<direction>`` marks for auditioning
(operator 2026-08-24, reversing the 2026-07-09 clean-``.mxl`` policy now that the sink is
``<direction>``, not the import-breaking ``<lyric>``). No ``.timeline.txt`` sidecar is written
in either mode (operator 2026-07-10: it served no purpose). The two composes are
module-scoped fixtures, so the heavy pipeline runs once per mode.
"""

import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

from driver import compose

from tests.genre_fixture import a_genre_with_interior_boundaries

_GENRE: str = a_genre_with_interior_boundaries()
# The seed only has to COMPOSE: this test is about annotation, not planner feasibility. Seed 13
# stopped composing when the 2026-09-23 re-sweep raised the far-point pile its drawn row owes past what
# that journey's far point can seat (an honest refusal, L021); seed 1 composes error-clean.
_BRIEF: dict = {"genre": _GENRE, "home_key": "C", "seed": 1}
_STEM: str = f"{_GENRE}_C_1"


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

    def check_musicxml_carries_annotation_under_annotate(self, annotated, plain) -> None:
        # The .mxl now carries the analysis overlay for AUDITIONING (operator 2026-08-24,
        # reversing the 2026-07-09 clean-.mxl policy): every channel -- boundary MARKS and the
        # tonal/chord/span BANDS alike -- is a left-aligned <words> <direction> (no boxed/centred
        # <rehearsal>: MuseScore frames those, refused 2026-08-24). It is emitted as <direction>,
        # NEVER a <lyric> (the import-breaking sink that prompted the 2026-07-09 policy stays
        # retired). The plain (annotate=False) .mxl stays clean urtext -- the falsifiable contrast.
        def _inner_xml(stem: Path) -> str:
            with zipfile.ZipFile(stem.with_suffix(".mxl")) as archive:
                name = next(n for n in archive.namelist()
                            if n.endswith(("musicxml", ".xml")) and "META" not in n)
                return archive.read(name).decode("utf-8")
        on: str = _inner_xml(annotated)
        assert 'halign="left"' in on, (
            "the annotated .mxl carries the analysis overlay as left-aligned <words> directions"
        )
        assert "<rehearsal" not in on, (
            "boundary marks are plain bold <words>, never a boxed/centred <rehearsal> (2026-08-24)"
        )
        assert '<lyric number="2"' not in on, (
            "annotation is a <direction>, never the retired <lyric> sink that broke the import"
        )
        assert 'halign="left"' not in _inner_xml(plain), (
            "the plain (annotate=False) .mxl stays clean urtext -- no annotation directions"
        )

    @pytest.mark.skipif(_find_lilypond() is None, reason="LilyPond not installed")
    def check_annotated_ly_compiles(self, annotated, tmp_path) -> None:
        result = subprocess.run(
            [_find_lilypond(), "-dno-print-pages", "-o", str(tmp_path / "out"),
             str(annotated.with_suffix(".ly"))],
            capture_output=True, text=True, timeout=180,
        )
        assert result.returncode == 0, f"lilypond rejected the annotated score:\n{result.stderr}"
