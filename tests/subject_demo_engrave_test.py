"""Tests for the subject-demo SCORE (output.subject_demo_pdf + subject_demo_spell).

The engraved score must tell the truth about the demonstration it engraves: its METRE
(the subject's own -- a 3/4 subject is barred in 3/4, not padded into 4/4, which silently
truncated a quarter-note off the end of every section), and its SPELLING (a minor line
sounds the melodic raise theory.leading_tone warrants, so the score must spell F#/G# --
and nothing else: an accidental from any other rule is a fault, not a spelling choice).
"""
import re
from fractions import Fraction

import pytest

from midi.subject_demo_seat import LEAD_CHANNEL, SUBJECT_ANCHOR_OCT, V_LEAD
from midi.subject_demo_timeline import DemoTimeline
from output.subject_demo_pdf import build_ly
from output.subject_demo_spell import spell

# A LilyPond note token: letter, optional 'is' raise, octave ticks, duration, optional dot.
_NOTE_TOKEN: re.Pattern[str] = re.compile(r"\b[a-g](?:is)?[',]*\d+\.?(?=[\s~])")


def _solo(metre: tuple[int, int], degrees: list[int], pitch_levels: list[int],
          home_key: str = "Am") -> DemoTimeline:
    """A one-section demonstration timeline: the subject alone, in *metre*."""
    tl = DemoTimeline(home_key=home_key, metre=metre)
    tl.solo("1. Subject", degrees=degrees, durations=[Fraction(1, 8)] * len(degrees),
            pitch_levels=pitch_levels, opening_octave=SUBJECT_ANCHOR_OCT,
            channel=LEAD_CHANNEL, velocity=V_LEAD)
    return tl


def _first_bar(ly: str) -> str:
    """The top staff's first engraved bar: the row carrying section 1's rehearsal mark,
    with that mark's markup stripped so only the bar's own tokens remain."""
    row = next(line for line in ly.splitlines() if '"1. Subject"' in line)
    return row.rsplit("}", 1)[-1]


def check_a_three_four_demo_is_barred_in_three_four() -> None:
    """A 3/4 subject filling its bar engraves as ONE 3/4 bar with every note in it.
    Engraved in 4/4 (the old hardwired metre) the section is measured against a 4/4 gap,
    so its last quarter-note of content falls outside the section and is DROPPED -- the
    bar shows four notes and a half-rest fill."""
    ly = build_ly(_solo((3, 4), [1, 2, 3, 4, 5, 4], [0, 1, 2, 3, 4, 3]), stem="x")
    assert "\\time 3/4" in ly, ly
    bar = _first_bar(ly)
    assert len(_NOTE_TOKEN.findall(bar)) == 6, bar        # no note truncated away
    assert " r" not in bar, bar                            # a full bar takes no rest fill


def check_a_four_four_demo_is_barred_in_four_four() -> None:
    """The 4/4 frame the engraver used to hardwire still engraves in 4/4."""
    ly = build_ly(_solo((4, 4), [1, 2, 3, 4, 5, 4, 3, 2], [0, 1, 2, 3, 4, 3, 2, 1]),
                  stem="x")
    assert "\\time 4/4" in ly, ly
    assert len(_NOTE_TOKEN.findall(_first_bar(ly))) == 8, ly


def check_a_minor_demo_engraves_the_melodic_raise() -> None:
    """Degree 7 not left by a descending step is the raised leading tone, and the degree 6
    stepping up into it is raised too (theory.leading_tone) -- the demo SOUNDS both, so the
    score spells both: G# and F# in the canonical A minor."""
    ly = build_ly(_solo((4, 4), [1, 2, 3, 4, 5, 6, 7, 1], [0, 1, 2, 3, 4, 5, 6, 7]),
                  stem="x")
    assert "\\key a \\minor" in ly, ly
    bar = _first_bar(ly)
    assert re.search(r"\bfis[',]*\d", bar), bar            # the melodic-minor 6th
    assert re.search(r"\bgis[',]*\d", bar), bar            # the raised leading tone


def check_a_major_demo_spells_no_accidental() -> None:
    """A major line carries no alteration at all, so a major demo is all white notes."""
    ly = build_ly(_solo((4, 4), [1, 2, 3, 4, 5, 6, 7, 1], [0, 1, 2, 3, 4, 5, 6, 7],
                        home_key="C"), stem="x")
    assert "\\key c \\major" in ly, ly
    assert "is" not in _first_bar(ly), ly


def check_the_speller_knows_exactly_the_two_raisable_degrees() -> None:
    """F#/G# are the minor line's warranted raise; every other accidental is REJECTED --
    the speller must never invent an enharmonic spelling for a pitch no rule can produce."""
    assert spell(66, "minor") == ("F", 1, 6), spell(66, "minor")   # F#4, the raised 6th
    assert spell(68, "minor") == ("G", 1, 7), spell(68, "minor")   # G#4, the leading tone
    assert spell(65, "minor") == ("F", 0, 6), spell(65, "minor")   # natural 6th, unaltered
    for midi, mode in ((66, "major"), (68, "major"),   # no major line is ever altered
                       (61, "minor"), (63, "minor"), (70, "minor")):  # C#, D#, A# in minor
        with pytest.raises(AssertionError):
            spell(midi, mode)
