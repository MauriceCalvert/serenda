"""Falsifiable checkers for the dissonance-artefact detector.

The detector's whole value is that it names what the engine ACTUALLY produced, so every
property here ships the case it must REJECT -- a detector that labels everything would look
identical on the happy path and would be worthless as proof.

The load-bearing property is the one the corpus classifier gets wrong: a retained tone
resolving DOWN and a retained tone resolving UP are different artefacts, and conflating them
is exactly what buried ~2,000 retardations in Bach under the label `passing`.
"""

import dataclasses
from fractions import Fraction

import pytest

from annotation.annotation_build import _artefact_labels
from theory.artefact_detect import detect
from theory.artefact_vocabulary import (
    ARTEFACT_ANTICIPATION,
    ARTEFACT_BY_CELL,
    ARTEFACT_KINDS,
    ARTEFACT_PEDAL,
    ARTEFACT_RETARDATION,
    ARTEFACT_SUSPENSION,
)
from common.domain import HarmonicGrid, Note
from common.testing.dto_builders import a_grid, a_note, a_plan, a_slot
from output.annotation_ly import artefact_lyric_lines
from tests.annotation_fixtures import build_sample_annotation

_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)

# A C-major tonic for the first half, a G-major dominant for the second. Two slots are the
# smallest grid on which "the harmony moved under this note" is expressible at all.
_C_MAJOR: frozenset[int] = frozenset({0, 4, 7})
_G_MAJOR: frozenset[int] = frozenset({7, 11, 2})
_F_MAJOR: frozenset[int] = frozenset({5, 9, 0})


def _two_slot_grid(second: frozenset[int]) -> HarmonicGrid:
    return a_grid(slots=(
        a_slot(start=Fraction(0), end=_H, chord_pcs=_C_MAJOR),
        a_slot(start=_H, end=Fraction(1), chord_pcs=second, numeral="V", root_pc=7),
    ))


def _two_slot_grid_from(first: frozenset[int], second: frozenset[int]) -> HarmonicGrid:
    return a_grid(slots=(
        a_slot(start=Fraction(0), end=_H, chord_pcs=first, numeral="IV", root_pc=5),
        a_slot(start=_H, end=Fraction(1), chord_pcs=second, numeral="V", root_pc=7),
    ))


def _line(pitches: list[int]) -> list:
    """Three contiguous crotchets in one voice, inside a single tonic slot."""
    return [
        a_note(pitch=p, onset=i * _Q, duration=_Q, voice=0)
        for i, p in enumerate(pitches)
    ]


# ---------------------------------------------------------------------------
# The cell the corpus classifier conflates
# ---------------------------------------------------------------------------


def check_a_retained_tone_resolving_down_is_a_suspension() -> None:
    """D held over a C-major chord and released downward onto C: the lean and its release."""
    found = detect(notes=_line([62, 62, 60]), grid=a_grid())
    assert len(found) == 1, found
    assert found[0].kind == ARTEFACT_SUSPENSION
    assert found[0].onset == _Q


def check_the_same_tone_resolving_up_is_a_retardation_not_a_suspension() -> None:
    """THE MUST-REJECT. Identical geometry but the release rises, and that single sign change
    is a different artefact. A detector that returned `suspension` here -- or that swept it
    into a residual `passing` bucket, as the corpus interpreter does -- would be the defect
    this detector exists to fix."""
    found = detect(notes=_line([62, 62, 64]), grid=a_grid())
    assert len(found) == 1, found
    assert found[0].kind == ARTEFACT_RETARDATION
    assert found[0].kind != ARTEFACT_SUSPENSION


# ---------------------------------------------------------------------------
# The SLOT decides membership, not the geometry
# ---------------------------------------------------------------------------


def check_a_chord_tone_is_never_an_artefact() -> None:
    """THE MUST-REJECT for the whole detector: E is the chord's own third, so holding it and
    stepping away is ordinary motion, not a lean. Same shape as the suspension above -- only
    the pitch's membership of `chord_pcs` differs, which is the only thing that may decide it."""
    found = detect(notes=_line([64, 64, 62]), grid=a_grid())
    assert found == (), found


def check_a_rest_between_notes_blocks_the_reading() -> None:
    """THE MUST-REJECT for adjacency: a tone separated from its neighbour by silence was
    neither stepped into nor stepped away from, whatever the pitches suggest. Reading it
    anyway would invent a resolution the ear never hears."""
    notes = [
        a_note(pitch=62, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=62, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=60, onset=Fraction(3, 4), duration=_Q, voice=0),   # a gap before it
    ]
    assert detect(notes=notes, grid=a_grid()) == ()


# ---------------------------------------------------------------------------
# Anticipation and pedal, each against its reject
# ---------------------------------------------------------------------------


def check_an_anticipation_lands_on_the_next_chords_tone_early() -> None:
    """D is foreign to the tonic but belongs to the dominant that follows; struck before the
    harmony arrives and held into it, it is the next chord sounding early."""
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=62, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=62, onset=_H, duration=_Q, voice=0),
    ]
    found = detect(notes=notes, grid=_two_slot_grid(_G_MAJOR))
    assert len(found) == 1, found
    assert found[0].kind == ARTEFACT_ANTICIPATION


def check_a_repeat_onto_a_foreign_tone_is_not_an_anticipation() -> None:
    """THE MUST-REJECT: the same repeated D, but the harmony it lands in does not contain D,
    so nothing was anticipated -- the tone merely persists. Anticipation is defined by WHAT it
    arrives at, never by the repeat alone."""
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=62, onset=_Q, duration=_Q, voice=0),
        a_note(pitch=62, onset=_H, duration=_Q, voice=0),
    ]
    assert detect(notes=notes, grid=_two_slot_grid(_C_MAJOR)) == ()


def check_a_pedal_is_a_tone_the_harmony_moves_under() -> None:
    """One sustained C across a chord change that does not contain C: the harmony moves, the
    tone does not, and it turns dissonant without lifting a finger."""
    notes = [a_note(pitch=60, onset=Fraction(0), duration=Fraction(1), voice=0)]
    found = detect(notes=notes, grid=_two_slot_grid(_G_MAJOR))
    assert len(found) == 1, found
    assert found[0].kind == ARTEFACT_PEDAL


def check_a_long_note_consonant_throughout_is_not_a_pedal() -> None:
    """THE MUST-REJECT: the same sustained C across the same slot boundary, but the second
    chord contains C too. Length alone is not a pedal -- a detector keying on duration would
    label every held note in the corpus."""
    notes = [a_note(pitch=60, onset=Fraction(0), duration=Fraction(1), voice=0)]
    assert detect(notes=notes, grid=_two_slot_grid(_C_MAJOR)) == ()


# ---------------------------------------------------------------------------
# A suspension straddles a harmony change -- so the pedal test must not claim it
# ---------------------------------------------------------------------------


def check_a_suspension_that_spans_a_harmony_change_is_not_a_pedal() -> None:
    """THE REGRESSION GUARD, and the reason `_classify` reads the step geometry first.

    A suspension straddles a chord change BY DEFINITION -- being caught by the moving
    harmony is what turns the held tone dissonant -- so `_spans_a_change` is true of every
    suspension ever written. A detector that asks "does it span a change?" before "does it
    resolve?" therefore labels the entire species `pedal`. This is not hypothetical: it
    masked the real 9-8 at the final cadence of prelude_arch C/4007, where A4 is prepared
    over IV, re-struck against the dominant and resolves down to G4.

    Here the held A sounds from inside the F-major slot across into the G-major one, where
    it is foreign, and then steps down. It is a suspension, and the pedal test must yield."""
    grid = _two_slot_grid_from(_F_MAJOR, _G_MAJOR)
    notes = [
        a_note(pitch=69, onset=Fraction(1, 8), duration=_Q, voice=0),   # prepared, consonant
        a_note(pitch=69, onset=Fraction(3, 8), duration=_Q, voice=0),   # spans the change
        a_note(pitch=67, onset=Fraction(5, 8), duration=_Q, voice=0),   # resolves down a step
    ]
    found = detect(notes=notes, grid=grid)
    assert len(found) == 1, found
    assert found[0].kind == ARTEFACT_SUSPENSION, found[0].kind
    assert found[0].kind != ARTEFACT_PEDAL


def check_a_tone_that_spans_a_change_without_resolving_is_still_a_pedal() -> None:
    """The other side of the same rule: strip the step resolution and the pedal reading is
    correct again. Without this the fix would simply have deleted the pedal."""
    grid = _two_slot_grid_from(_F_MAJOR, _G_MAJOR)
    notes = [a_note(pitch=69, onset=Fraction(1, 8), duration=Fraction(3, 4), voice=0)]
    found = detect(notes=notes, grid=grid)
    assert len(found) == 1, found
    assert found[0].kind == ARTEFACT_PEDAL


# ---------------------------------------------------------------------------
# Totality: the reason there is no residual branch
# ---------------------------------------------------------------------------


def check_every_step_geometry_cell_has_a_name() -> None:
    """The cross-product of the four MOVING approaches and departures, plus the retained
    approach, is covered exhaustively -- so `_classify` cannot reach a KeyError and cannot
    need a catch-all. The absence of a residual bucket is the property; a classifier with one
    is how a real artefact gets filed as something else at confidence 0.2."""
    moving = ("step_up", "step_down", "leap_up", "leap_down")
    for approach in moving:
        for departure in moving:
            assert (approach, departure) in ARTEFACT_BY_CELL, (approach, departure)
    for departure in moving:
        assert ("retained", departure) in ARTEFACT_BY_CELL, departure
    assert len(ARTEFACT_BY_CELL) == len(moving) * len(moving) + len(moving)
    assert set(ARTEFACT_BY_CELL.values()) <= ARTEFACT_KINDS


# ---------------------------------------------------------------------------
# A double-stop is a chord, not two notes of a line (finding #0378)
# ---------------------------------------------------------------------------


def _double_stop_across_a_change() -> tuple[list[Note], HarmonicGrid]:
    """The #0378 shape. A double-stop -- head A4 with its pseudo-third C6 a tenth above (the
    duetto's Device D) -- is struck consonant over IV and held across the change into V, where BOTH
    members are foreign; the head then steps down onto G4. The UPPER member is listed first, so the
    reading cannot lean on input order."""
    grid = _two_slot_grid_from(_F_MAJOR, _G_MAJOR)
    notes = [
        a_note(pitch=69, onset=Fraction(1, 8), duration=_Q, voice=0),   # prepared, consonant
        a_note(pitch=84, onset=Fraction(3, 8), duration=_Q, voice=0),   # upper member C6
        a_note(pitch=69, onset=Fraction(3, 8), duration=_Q, voice=0),   # head A4, spans the change
        a_note(pitch=67, onset=Fraction(5, 8), duration=_Q, voice=0),   # the head steps down
    ]
    return notes, grid


def check_a_double_stop_is_read_as_its_head_line() -> None:
    """THE #0378 REPRO. Read as four successive notes, each chord member has its PARTNER for a
    neighbour: adjacency fails, the geometry falls silent, and both members fall through to the
    pedal test -- two `pedal` labels at one instant in one voice. Read as the voice's LINE, the
    chord is its head, which carries ONE label, and the head's real neighbours name it: a prepared
    tone caught by the moving harmony and released down a step is a suspension, not a pedal."""
    notes, grid = _double_stop_across_a_change()
    found = detect(notes=notes, grid=grid)
    assert [(a.voice, a.onset, a.kind) for a in found] == [
        (0, Fraction(3, 8), ARTEFACT_SUSPENSION),
    ], found


def check_the_labels_of_a_double_stop_engrave() -> None:
    """The finding's own failure, end to end: the labels the annotation builder makes for the
    #0378 shape pass the LilyPond artefact line's within-voice overlap guard, which refused the
    two-`pedal` list with 'starts at 3/8, inside the previous label which runs to 5/8'."""
    notes, grid = _double_stop_across_a_change()
    labels = _artefact_labels(notes=notes, plan=a_plan(harmonic_grid=grid))
    annotation = dataclasses.replace(build_sample_annotation(), artefacts=labels)
    lines = artefact_lyric_lines(annotation, {0: 1})
    assert len(lines[1]) == 1 and lines[2] == [], lines


def check_a_partial_overlap_in_one_voice_is_refused() -> None:
    """THE MUST-REJECT at the producer. Two notes of one voice that overlap without being a chord
    (distinct onsets) would anchor two overlapping labels on one strand; the detector refuses the
    input (D008) rather than emit a list the engraver must reject. Both pitches are chord tones, so
    there is nothing to label: only the line reading can refuse this."""
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),       # 0 .. 1/4
        a_note(pitch=64, onset=Fraction(1, 8), duration=_Q, voice=0),    # 1/8 .. 3/8
    ]
    with pytest.raises(AssertionError, match="overlapping notes in voice 0"):
        detect(notes=notes, grid=a_grid())


def check_a_co_onset_pair_of_unequal_duration_is_refused() -> None:
    """THE MUST-REJECT for the chord tolerance: co-onset notes of UNEQUAL duration are a partial
    overlap, not a chord, so there is no head to read and the detector refuses (D008)."""
    notes = [
        a_note(pitch=60, onset=Fraction(0), duration=_Q, voice=0),
        a_note(pitch=64, onset=Fraction(0), duration=Fraction(1, 8), voice=0),
    ]
    with pytest.raises(AssertionError, match="unequal duration"):
        detect(notes=notes, grid=a_grid())
