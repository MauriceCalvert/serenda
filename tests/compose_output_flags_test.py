"""The compose output-artifact policy (operator 2026-07-09).

Three behaviours, each with the fixture that would FAIL if it regressed:
  - the default output OMITS the replay ``.humanise.json``; ``write_sidecar=True``
    (the lab) brings it back;
  - MusicXML is emitted ONLY as compressed ``.mxl`` -- never a plain ``.musicxml``
    beside it;
  - ``pdf=True`` compiles the engraved ``.ly`` to ``<stem>.pdf`` (LilyPond), and
    the ``#``-in-path compile is exercised directly on the shared helper.
``.trace`` always ships. The composes are module-scoped so the heavy pipeline
runs once per mode.
"""

import glob
import shutil
from pathlib import Path

import pytest

from driver import compose
from output.pdf_compile import compile_pdf
from tests.genre_fixture import a_composable_genre

_GENRE: str = a_composable_genre()
_BRIEF: dict = {"genre": _GENRE, "home_key": "C", "seed": 13}
_STEM: str = f"{_GENRE}_C_13"

_MINIMAL_LY: str = (
    '\\version "2.24.0"\n'
    "\\score { \\new Staff { c'4 d' e' f' } }\n"
)


def _have_lilypond() -> bool:
    if shutil.which("lilypond") is not None:
        return True
    return bool(glob.glob(r"C:\Program Files\lilypond-*\bin\lilypond.exe"))


@pytest.fixture(scope="module")
def default_out(tmp_path_factory) -> Path:
    out: Path = tmp_path_factory.mktemp("default")
    compose(brief_dict=dict(_BRIEF), output_dir=out, notation=True, pdf=False)
    return out


@pytest.fixture(scope="module")
def sidecar_out(tmp_path_factory) -> Path:
    out: Path = tmp_path_factory.mktemp("sidecar")
    compose(brief_dict=dict(_BRIEF), output_dir=out, notation=True, pdf=False,
            write_sidecar=True)
    return out


class CheckDefaultOutput:
    def check_no_humanise_json_by_default(self, default_out) -> None:
        assert not (default_out / f"{_STEM}.humanise.json").exists(), (
            "the replay sidecar is not part of the default output (operator 2026-07-09)"
        )

    def check_only_mxl_never_plain_musicxml(self, default_out) -> None:
        assert (default_out / f"{_STEM}.mxl").exists(), "the compressed MusicXML ships"
        assert not (default_out / f"{_STEM}.musicxml").exists(), (
            "MusicXML ships ONLY as the compressed .mxl, never a plain .musicxml"
        )

    def check_ly_and_trace_ship(self, default_out) -> None:
        assert (default_out / f"{_STEM}.ly").exists(), "the LilyPond source ships"
        assert (default_out / f"{_STEM}.trace").exists(), ".trace always ships"

    def check_no_pdf_when_pdf_false(self, default_out) -> None:
        assert not (default_out / f"{_STEM}.pdf").exists(), "pdf=False writes no PDF"


class CheckSidecarOptIn:
    def check_write_sidecar_emits_the_humanise_json(self, sidecar_out) -> None:
        assert (sidecar_out / f"{_STEM}.humanise.json").exists(), (
            "write_sidecar=True (the lab) persists the replay sidecar"
        )


class CheckPdfCompile:
    @pytest.mark.skipif(not _have_lilypond(), reason="LilyPond not installed")
    def check_compile_pdf_produces_a_pdf(self, tmp_path) -> None:
        ly: Path = tmp_path / "score.ly"
        ly.write_text(_MINIMAL_LY, encoding="utf-8")
        out: Path = tmp_path / "score.pdf"
        assert compile_pdf(ly_path=ly, out_pdf=out) == out and out.exists()

    @pytest.mark.skipif(not _have_lilypond(), reason="LilyPond not installed")
    def check_compile_pdf_survives_a_sharp_in_the_source_path(self, tmp_path) -> None:
        # A sharp home key stems the .ly 'prelude_F#_42.ly'; LilyPond reads '#'
        # as Scheme, so the helper must compile through a '#'-free temp stem.
        g: str = a_composable_genre()
        sharp_dir: Path = tmp_path / "F#_piece"
        sharp_dir.mkdir()
        ly: Path = sharp_dir / f"{g}_F#_42.ly"
        ly.write_text(_MINIMAL_LY, encoding="utf-8")
        out: Path = sharp_dir / f"{g}_F#_42.pdf"
        assert compile_pdf(ly_path=ly, out_pdf=out).exists(), (
            "a '#' in the source path must not break the compile"
        )

    def check_compile_pdf_throws_on_a_missing_ly(self, tmp_path) -> None:
        with pytest.raises(AssertionError):
            compile_pdf(ly_path=tmp_path / "absent.ly", out_pdf=tmp_path / "x.pdf")

    @pytest.mark.skipif(not _have_lilypond(), reason="LilyPond not installed")
    def check_compose_pdf_true_compiles_the_pdf(self, tmp_path) -> None:
        out: Path = tmp_path / "run"
        compose(brief_dict=dict(_BRIEF), output_dir=out, notation=True, pdf=True)
        assert (out / f"{_STEM}.pdf").exists(), "pdf=True compiles the engraved .ly"

    def check_no_pdf_when_notation_off(self, tmp_path) -> None:
        out: Path = tmp_path / "run"
        compose(brief_dict=dict(_BRIEF), output_dir=out, notation=False, pdf=True)
        assert not (out / f"{_STEM}.pdf").exists(), (
            "pdf is a no-op with no engraved .ly to compile"
        )
        assert not (out / f"{_STEM}.mxl").exists(), "notation off engraves nothing"
