"""Falsifiable tests for the chord-tone realisation reading (#0291 question 3).

Each check ships a reject fixture, because every claim this module makes is a claim the
#0291 ruling turns on. The rejects are the ways the measurement could flatter the seventh:
a tone that never sounds counted as present, an arpeggio counted as vertical, a passing
tone counted as a leapt-to rung, a doubtful melodic successor counted as a shape, and a
per-movement rate computed over a handful of spans.
"""
from __future__ import annotations

import itertools

import pytest

from analysis.harmony.harmony_rung_report import RungRow, per_movement, rung_rates
from analysis.harmony.harmony_rungs import (
    RungReading, predecessors, read_rungs, shape_of,
)
from corpus.tools.canonical.decorate_read import DecoNote

# C dom7 = C E G Bb; the seventh is pitch class 10.
_ROOT_PC = 0
_SEVENTH_PC = 10
# `predecessors` keys on note_id and needs nothing of it but uniqueness. A counter, rather
# than an id built from offset and pitch: that would be arithmetic across two musical units
# (L028) to manufacture a number whose only property is that it differs.
_IDS = itertools.count(1)


def _note(*, offset: float, duration: float, midi: int, actuator: int = 1,
          leap_or_step: str | None = None, contour: str | None = None,
          mel_doubt: int = 0) -> DecoNote:
    """One decorated note. `leap_or_step`/`contour` describe the interval to its SUCCESSOR
    in its own stream, which is how the corpus stores them."""
    return DecoNote(note_id=next(_IDS), actuator=actuator, midi=midi,
                    offset=offset, duration=duration, duration_doubt=0, bar=None,
                    beat=None, mel_interval=None, leap_or_step=leap_or_step,
                    contour=contour, mel_doubt=mel_doubt, beat_strength=None,
                    on_beat=None, degree=None, inflection=None,
                    # the coordinate fold theory/chord_spelling.py declares, not a sum:
                    pitch_class=midi % 12)  # lawcheck: L028 MIDI number -> pitch class


def _arpeggio() -> list[DecoNote]:
    """C4 E4 G4 Bb4 in one stream, four sixteenths -- a broken C7, each tone leapt to.

    Offsets are written out rather than stepped from a loop index: an index times a duration
    is arithmetic across two units (L028) even when it lands on the right number.
    """
    return [_note(offset=offset, duration=0.0625, midi=midi, leap_or_step="leap",
                  contour="up")
            for offset, midi in ((0.0, 60), (0.0625, 64), (0.125, 67), (0.1875, 70))]


def _read(notes: list[DecoNote], *, hi: float = 0.25,
          quality: str = "dom7") -> dict[str, RungReading]:
    return {r.rung: r for r in read_rungs(notes=notes, before=predecessors(notes), lo=0.0,
                                          hi=hi, root_pc=_ROOT_PC, quality=quality)}


def check_rungs_are_named_by_the_corpus_inversion() -> None:
    """The 10th semitone of a dom7 is the SEVENTH -- named by `interpret_chords.inversion`,
    the same function `tHarmony.inversion` is written from, never re-bucketed here."""
    rungs = _read(_arpeggio())
    assert sorted(rungs) == ["fifth", "root", "seventh", "third"]
    assert rungs["seventh"].pitch_class == _SEVENTH_PC
    # reject: on a plain triad there is no seventh rung at all, so a caller cannot read one
    # out of a chord the corpus never named as having one.
    assert "seventh" not in _read(_arpeggio()[:3], quality="major")


def check_an_arpeggiated_seventh_is_present_and_leapt_to_but_never_vertical() -> None:
    """The renderer's own case: four tones stated in succession in one voice."""
    seventh = _read(_arpeggio())["seventh"]
    assert seventh.mass > 0.0 and seventh.shape == "leapt_to"
    # reject: succession is not harmony. Nothing sounds against the seventh, so a reading
    # that called this vertical would count a two-voice texture as stating four tones.
    assert not seventh.vertical
    # reject: the seventh arrives on the last sixteenth, so it is NOT stated with the chord.
    assert not seventh.at_onset
    assert _read(_arpeggio())["root"].at_onset


def check_a_held_tone_against_the_seventh_reads_vertical() -> None:
    """A second stream holding the root under the arpeggio: now the dissonance sounds."""
    notes = sorted(_arpeggio() + [_note(offset=0.0, duration=0.25, midi=48, actuator=2)],
                   key=lambda n: (n.offset, n.midi))
    assert _read(notes)["seventh"].vertical


def check_an_absent_seventh_is_not_counted_present() -> None:
    """A triad sounding under a `dom7` label: the seventh is absent, and says so."""
    seventh = _read(_arpeggio()[:3])["seventh"]
    # reject: mass 0 with `at_onset`/`vertical` true would let a chord nobody played score.
    assert seventh.mass == 0.0 and not seventh.at_onset and not seventh.vertical
    assert seventh.shape == "edge" and seventh.carrier == -1


def check_a_step_through_is_passing_and_a_reversal_is_a_neighbour() -> None:
    """The other half of the question: a tone walked through is not a rung."""
    up = _note(offset=0.0, duration=0.0625, midi=69, leap_or_step="step", contour="up")
    through = _note(offset=0.0625, duration=0.0625, midi=70, leap_or_step="step",
                    contour="up")
    back = _note(offset=0.0625, duration=0.0625, midi=70, leap_or_step="step",
                 contour="down")
    assert shape_of(note=through, before=up) == "passing"
    # reject: the same two steps REVERSING is a neighbour, not a passing tone -- collapsing
    # them would hide a decorated chord tone inside the passing rate.
    assert shape_of(note=back, before=up) == "neighbour"
    # reject: a repeat INTO the tone is a preparation, which is neither of those and is the
    # one shape that makes a seventh a stated dissonance without any leap at all.
    held = _note(offset=0.0, duration=0.0625, midi=70, leap_or_step="step", contour="same")
    assert shape_of(note=back, before=held) == "prepared"


def check_a_doubtful_melodic_successor_abstains() -> None:
    """`mel_doubt` says the corpus does not stand behind that successor, so neither do we."""
    before = _note(offset=0.0, duration=0.0625, midi=64, leap_or_step="leap", contour="up",
                   mel_doubt=1)
    after = _note(offset=0.0625, duration=0.0625, midi=70, leap_or_step="leap",
                  contour="up")
    # reject: without the abstention this reads `leapt_to` and inflates the rung rate with
    # an interval the corpus flagged as not a melodic one.
    assert shape_of(note=after, before=before) == "doubtful"
    assert shape_of(note=after, before=None) == "edge"


def check_a_chord_named_over_silence_is_refused() -> None:
    """The identifier cannot name a chord over silence, so neither can a reading of one."""
    with pytest.raises(AssertionError):
        read_rungs(notes=_arpeggio(), before=predecessors(_arpeggio()), lo=8.0, hi=9.0,
                   root_pc=_ROOT_PC, quality="dom7")


def _row(*, movement: int, shape: str, at_onset: bool = True) -> RungRow:
    return RungRow(movement=movement, actuators=2, seventh_chord=True, inversion=0,
                   reading=RungReading(rung="seventh", pitch_class=_SEVENTH_PC, mass=0.25,
                                       share=0.25, at_onset=at_onset, vertical=False,
                                       shape=shape, carrier=1))


def check_shape_rates_divide_by_the_decided_readings_only() -> None:
    """Two decided readings and two abstentions: `leapt_to` is a half, not a quarter."""
    rows = [_row(movement=1, shape="leapt_to"), _row(movement=1, shape="passing"),
            _row(movement=1, shape="edge"), _row(movement=1, shape="doubtful")]
    rates = rung_rates(rows=rows, rung="seventh")
    assert rates["n"] == 4.0 and rates["decided"] == 2.0
    # reject: dividing by n would report 25% and understate every shape by the abstention
    # rate -- the failure that would make a real practice look like a marginal one.
    assert rates["leapt_to"] == pytest.approx(0.5)
    assert rates["at_onset"] == pytest.approx(1.0)


def check_per_movement_drops_a_movement_below_the_floor() -> None:
    """A rate over a handful of spans is noise, and noise widens the reported spread."""
    rows = ([_row(movement=1, shape="leapt_to", at_onset=True)] * 4
            + [_row(movement=2, shape="leapt_to", at_onset=False)])
    p10, median, p90 = per_movement(rows=rows, rung="seventh", field="at_onset", floor=4)
    # reject: with movement 2 counted, the p10 would be 0.0 -- one span masquerading as a
    # piece's habit.
    assert (p10, median, p90) == (1.0, 1.0, 1.0)
    with pytest.raises(AssertionError):
        per_movement(rows=rows, rung="seventh", field="at_onset", floor=99)
