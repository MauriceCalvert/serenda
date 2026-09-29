"""Compressed-MusicXML (.mxl) container fixtures (notation_output.md S5).

write_musicxml is suffix-driven: `.mxl` -> a ZIP container, `.musicxml`/`.xml`
-> a plain document, anything else -> a hard error. These pin all three
branches (a falsifiable guard ships with the case it must reject).
"""

import zipfile
from fractions import Fraction
from xml.etree.ElementTree import fromstring

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from output.musicxml_writer import write_musicxml
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _bar_of_16ths():
    return [
        a_note(pitch=[72, 74, 76, 77, 79, 77, 76, 74][k % 8],
               onset=_f(k, 16), duration=_f(1, 16), voice=0,
               degree=[1, 2, 3, 4, 5, 4, 3, 2][k % 8])
        for k in range(16)
    ] + [
        a_note(pitch=p, onset=_f(k, 4), duration=_f(1, 4), voice=1, degree=d)
        for k, (p, d) in enumerate(zip([48, 52, 55, 52], [1, 3, 5, 3]))
    ]


def _write(path, **kw):
    """Engrave one fixed bar to *path* through the real writer; returns *path*."""
    scoring = formed(a_scoring(), formation="keyboard_2")
    stream, header = build_score_source(
        notes=_bar_of_16ths(),
        grid=a_grid(slots=(a_slot(start=_f(0), end=_f(64)),)),
        brief=a_brief(metre=(4, 4)), scoring=scoring, total_bars=1, tempo_bpm=96,
    )
    config = config_for(scoring)
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
    tags = layout.tags
    write_musicxml(notes=stream, tags=tags, header=header, config=config,
                   path=path, homes=layout.homes, **kw)
    return path


class CheckMxlContainer:
    def check_mxl_is_a_zip_with_container_and_rootfile(self, tmp_path) -> None:
        path = _write(tmp_path / "piece.mxl")
        assert zipfile.is_zipfile(path), "an .mxl must be a ZIP archive"
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            assert "META-INF/container.xml" in names
            container = fromstring(
                archive.read("META-INF/container.xml").decode("utf-8"))
            rootfile = container.find("rootfiles/rootfile")
            assert rootfile is not None, "container.xml has no <rootfile>"
            inner = rootfile.get("full-path")
            assert inner == "piece.musicxml" and inner in names, (
                "container.xml must point at the stored score rootfile"
            )
            score_text = archive.read(inner).decode("utf-8")
            score = fromstring(score_text[score_text.index("<score-partwise"):])
            assert score.tag == "score-partwise", "rootfile is not a MusicXML score"

    def check_mxl_is_byte_reproducible(self, tmp_path) -> None:
        # Same output name in two dirs -> identical bytes (fixed ZIP timestamps).
        one = tmp_path / "one"; one.mkdir()
        two = tmp_path / "two"; two.mkdir()
        first = _write(one / "piece.mxl").read_bytes()
        second = _write(two / "piece.mxl").read_bytes()
        assert first == second, "two renders of one score must yield identical .mxl bytes"


class CheckSuffixDispatch:
    def check_musicxml_suffix_stays_plaintext(self, tmp_path) -> None:
        path = _write(tmp_path / "piece.musicxml")
        assert not zipfile.is_zipfile(path), ".musicxml must stay an uncompressed document"
        assert path.read_text(encoding="utf-8").startswith("<?xml")

    def check_unknown_suffix_is_rejected(self, tmp_path) -> None:
        with pytest.raises(AssertionError):
            _write(tmp_path / "piece.foo")
