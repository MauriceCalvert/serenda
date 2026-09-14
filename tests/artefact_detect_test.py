"""Falsifiable checkers for the dissonance-artefact detector.

The detector's whole value is that it names what the engine ACTUALLY produced, so every
property here ships the case it must REJECT -- a detector that labels everything would look
identical on the happy path and would be worthless as proof.

The load-bearing property is the one the corpus classifier gets wrong: a retained tone
resolving DOWN and a retained tone resolving UP are different artefacts, and conflating them
is exactly what buried ~2,000 retardations in Bach under the label `passing`.
"""

from fractions import Fraction

from theory.artefact_detect import (
    ARTEFACT_ANTICIPATION,
    ARTEFACT_KINDS,
    ARTEFACT_PEDAL,
    ARTEFACT_RETARDATION,
    ARTEFACT_SUSPENSION,
    _NAME_BY_CELL,
    detect,
)
from common.domain import HarmonicGrid
from common.testing.dto_builders import a_grid, a_note, a_slot

_Q: Fraction = Fraction(1, 4)
_H: Fraction = Fraction(1, 2)

# A C-major tonic for the first half, a G-major dominant for the second. Two slots are the
# smallest grid on which "the harmony moved under this note" is expressible at all.
_C_MAJOR: frozenset[int] = frozenset({0, 4, 7})
_G_MAJOR: frozenset[int] = frozenset({7, 11, 2})


def _two_slot_grid(second: frozenset[int]) -> HarmonicGrid:
    return a_grid(slots=(
        a_slot(start=Fraction(0), end=_H, chord_pcs=_C_MAJOR),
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
            assert (approach, departure) in _NAME_BY_CELL, (approach, departure)
    for departure in moving:
        assert ("retained", departure) in _NAME_BY_CELL, departure
    assert len(_NAME_BY_CELL) == len(moving) * len(moving) + len(moving)
    assert set(_NAME_BY_CELL.values()) <= ARTEFACT_KINDS
