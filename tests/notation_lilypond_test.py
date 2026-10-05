"""LilyPond emission fixtures (notation_output.md S6, S11.7)."""

import dataclasses
import re
import shutil
import subprocess
from fractions import Fraction

import pytest

from common.testing.dto_builders import a_brief, a_grid, a_note, a_scoring, a_slot
from tests.formed_scoring import formed
from output.lilypond_writer import write_lilypond
from output.score_source import build_score_source
from output.staff_layout import config_for, resolve_layout

_f = Fraction


def _grid():
    return a_grid(slots=(a_slot(start=_f(0), end=_f(64)),))


def _emit(tmp_path, notes, *, total_bars=2, metre=(4, 4), tempo_term=None,
          anacrusis=_f(0), midi=False):
    scoring = formed(a_scoring(), formation="keyboard_2")
    brief = a_brief(metre=metre)
    if tempo_term is not None:
        brief = dataclasses.replace(brief, tempo_term=tempo_term)
    stream, header = build_score_source(
        notes=notes, grid=_grid(), brief=brief, scoring=scoring,
        total_bars=total_bars, tempo_bpm=96, anacrusis=anacrusis,
    )
    config = config_for(scoring)
    layout = resolve_layout(notes=stream, header=header, config=config, planned_homes=None)
    tags = layout.tags
    path = tmp_path / "piece.ly"
    write_lilypond(notes=stream, tags=tags, header=header, config=config, path=path, homes=layout.homes,
                   midi=midi)
    return path, path.read_text(encoding="utf-8"), (stream, tags)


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


class CheckMidiBlock:
    """The score video's `.ly` carries a `\\midi` block (ly2video refuses one without); the PDF's never."""

    def check_no_midi_block_by_default(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert "\\midi" not in text, "the PDF's .ly must not grow a \\midi block"

    def check_midi_block_follows_the_layout_inside_the_score(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths(), midi=True)
        lines = text.rstrip("\n").split("\n")
        assert lines[-1] == "}" and lines[-2] == "  \\midi { }", "the \\midi block closes the \\score"
        assert text.count("\\midi") == 1
        assert text.index("\\layout {") < text.index("\\midi { }")


class CheckSkeleton:
    def check_version_first_and_tagline_off(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert text.startswith('\\version "2.24'), "\\version governs convert-ly"
        assert "tagline = ##f" in text

    def check_pianostaff_with_named_staves(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert "\\new PianoStaff <<" in text, "a StaffGroup bracket is wrong for keyboard"
        assert '\\new Staff = "up"' in text and '\\new Staff = "down"' in text

    def check_global_spine_spliced_into_both_staves(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert text.count("\\global") == 2
        assert "\\key c \\major" in text
        assert "\\time 4/4" in text
        assert '\\bar "|."' in text, "the final barline must be emitted"

    def check_unmarked_page_prints_metronome_only(self, tmp_path) -> None:
        # Operator ruling 2026-07-03: the page always carries a tempo; with
        # no affect term the metronome mark stands alone (no fabricated word).
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert "\\tempo 4 = 96" in text
        assert '\\tempo "' not in text

    def check_header_credits_and_title_air(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert 'composer = "S\u00e9renda"' in text
        assert 'instrument = "Harpsichord"' in text
        assert "markup-system-spacing.basic-distance" in text, (
            "the title needs air below it (operator, 2026-07-03)"
        )
        assert "top-system-spacing.basic-distance" in text, (
            "later pages need air above the first system too"
        )
        assert 'Optima nova LT Pro Light' in text, (
            "the page text face (operator, 2026-07-03: not the bold serif)"
        )
        assert "bookTitleMarkup" in text, "normal-weight titling override"

    def check_compound_tempo_dotted_quarter(self, tmp_path) -> None:
        notes = [
            a_note(pitch=[72, 74, 76][k % 3], onset=_f(k, 8), duration=_f(1, 8),
                   voice=0, degree=[1, 2, 3][k % 3])
            for k in range(6)
        ]
        _, text, _ = _emit(tmp_path, notes, metre=(6, 8), total_bars=1,
                           tempo_term="Andante")
        assert '\\tempo "Andante" 4. = 64' in text

    def check_anacrusis_partial(self, tmp_path) -> None:
        notes = [a_note(pitch=72, onset=_f(0), duration=_f(1, 8), voice=0, degree=1)]
        _, text, _ = _emit(tmp_path, notes, anacrusis=_f(1, 8))
        assert "\\partial 8" in text


class CheckAccidentalsAsInput:
    def check_automatic_engraver_suppressed(self, tmp_path) -> None:
        _, text, _ = _emit(tmp_path, _bar_of_16ths())
        assert "\\set Staff.autoAccidentals = #'()" in text
        assert "\\set Staff.autoCautionaries = #'()" in text

    def check_gis_survives_with_forced_glyph(self, tmp_path) -> None:
        notes = [a_note(pitch=68, onset=_f(0), duration=_f(1, 4), voice=0, degree=5)]
        _, text, _ = _emit(tmp_path, notes, total_bars=1)
        assert "gis'!4" in text, "the spelling lives in the NAME; A5's glyph in !"
        assert "aes" not in text

    def check_glyph_set_matches_a5_exactly(self, tmp_path) -> None:
        notes = [
            a_note(pitch=66, onset=_f(0), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=66, onset=_f(1, 4), duration=_f(1, 4), voice=0, degree=4),
            a_note(pitch=77, onset=_f(1, 2), duration=_f(1, 4), voice=0, degree=4),
        ]
        _, text, (stream, tags) = _emit(tmp_path, notes, total_bars=1)
        forced = len(re.findall(r"[a-g](?:is|es)*'*,*[!]", text))
        cautionary = len(re.findall(r"[a-g](?:is|es)*'*,*[?]", text))
        want_forced = sum(
            1 for t in tags if t.accidental is not None and not t.courtesy
        )
        want_cautionary = sum(1 for t in tags if t.courtesy)
        assert (forced, cautionary) == (want_forced, want_cautionary), (
            "LilyPond must draw neither more nor fewer accidentals than A5"
        )
