# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""A countersubject sounding off the frame's chord on a beat, priced (counterpoint.law_off_chord).

Must-reject: the countersubject publish 025 bar 2 sounded (degrees 6-7-6-5-6-1 over the tonic subject, C major, frame I)
sounds three beats off the chord; so does the first re-solve's line, which held that 6 across beats 2 and 3 from a weak
sixteenth; and a suspension held past its first beat. Must-pass: a chord-tone line, and a suspension -- a tone of V held
across the change to I for one beat. Priced solve, on the very subject publish 025 drew (library row CCOCNDXG): over
the same draws (the price consumes no randomness) the off-chord price never sounds more than the library solve without
it, and sounds strictly fewer in total (E007: else the fixture proves nothing).
"""

import random
from fractions import Fraction

import pytest

import counterpoint.solve_class as solve_class
from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.duration_window import default_window
from counterpoint.frame import MODE_OCTAVE, SolveFrame
from counterpoint.geometry import cell_geometry
from counterpoint.law_off_chord import off_chord_count, pair_off_chord
from counterpoint.solve_complex import solve_frozen_subject
from counterpoint.solve_layered import FrozenVoice
from subject_generator.subject_dcp_bridge import _solver_ranges, resolve_slots
from tests.counterpoint.solve_complex_test import _Brief, _frame

# C major, frame I (C E G): the cells are sixteenths, the beats cells 0, 4, 8 and 12.
_C, _D, _E, _F, _G, _A, _B = 60, 62, 64, 65, 67, 69, 71

# Library row CCOCNDXG's subject (data/counterpoint/subjects.yaml), the line publish 025 drew.
_SUBJECT = FrozenVoice(
    degrees=[1, 1, 7, 1, 2, 1, 5, 6],
    durations=[Fraction(s) for s in ("1/4", "1/16", "1/16", "1/16", "1/16", "1/8", "1/8", "1/4")],
    pitch_levels=[0, 0, -1, 0, 1, 0, 4, 5],
)


def _grid(notes: list[tuple[int, int, int]], cells: int) -> tuple[list[int], list[int]]:
    """Per-cell (midi, attack) for one line given as (first cell, length in cells, midi)."""
    midi, attack = [0] * cells, [0] * cells
    for start, length, pitch in notes:
        for c in range(start, start + length):
            midi[c], attack[c] = pitch, int(c == start)
    return midi, attack


def _count(notes: list[tuple[int, int, int]]) -> int:
    frame = _frame(MODE_OCTAVE)
    geom = cell_geometry(frame=frame)
    subject_midi, subject_attack = _grid([(0, 16, _C)], geom.n_cells)
    midi, attack = _grid(notes, geom.n_cells)
    return off_chord_count(frame=frame, geom=geom, midi=[subject_midi, midi], attack=[subject_attack, attack], v=1)


def check_the_publish_025_countersubject_sounds_three_beats_off_the_chord() -> None:
    """A-B-A-G (eighths), A, C (crotchets): A struck on beats 1, 2 and 3 is outside C-E-G; C on beat 4 is inside."""
    assert _count([(0, 2, _A), (2, 2, _B), (4, 2, _A), (6, 2, _G), (8, 4, _A), (12, 4, _C)]) == 3


def check_a_note_held_into_a_beat_counts() -> None:
    """The first re-solve's line: G, F, A held across beat 2, G, F, A held across beat 3, C. Under one I chord the
    held A is no suspension: beats 2 and 3 sound the C-A dyad of publish 025 again."""
    assert _count([(0, 2, _G), (2, 1, _F), (3, 2, _A), (5, 1, _G), (6, 1, _F), (7, 5, _A), (12, 4, _C)]) == 2


def _two_chords(notes: list[tuple[int, int, int]]) -> int:
    """The count under V (cells 0-7) then I (cells 8-15)."""
    frame = SolveFrame(metre=(4, 4), window=default_window(),
                       slots=resolve_slots(home_key="C", skeleton=["V", "I"], n_bars=1, metre=(4, 4)),
                       voice_ranges=_solver_ranges(brief=_Brief()), n_bars=1, invertibility=MODE_OCTAVE)
    geom = cell_geometry(frame=frame)
    subject_midi, subject_attack = _grid([(0, 16, _G)], geom.n_cells)
    midi, attack = _grid(notes, geom.n_cells)
    return off_chord_count(frame=frame, geom=geom, midi=[subject_midi, midi], attack=[subject_attack, attack], v=1)


def check_a_suspension_is_excused_for_one_beat() -> None:
    """B (a tone of V) held across the change to I on beat 3 is a suspension; resolved to C on beat 4 it costs
    nothing, held on into beat 4 it counts, and STRUCK on beat 3 it is no suspension at all."""
    assert _two_chords([(0, 4, _G), (4, 2, _D), (6, 6, _B), (12, 4, _C)]) == 0
    assert _two_chords([(0, 4, _G), (4, 2, _D), (6, 10, _B)]) == 1
    assert _two_chords([(0, 4, _G), (4, 4, _D), (8, 4, _B), (12, 4, _C)]) == 1


def check_a_chord_tone_line_sounds_nothing_off() -> None:
    assert _count([(0, 4, _E), (4, 4, _G), (8, 4, _E), (12, 4, _C)]) == 0


def _solved(families: tuple) -> list:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(solve_class, "LIBRARY_FAMILIES", families)
        return solve_frozen_subject(frame=_frame(MODE_OCTAVE), subject=_SUBJECT, rng=random.Random(3), limit=6,
                                    restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_class=True)


def check_the_price_sounds_fewer_off_chord_beats_on_the_same_draws() -> None:
    full: tuple = solve_class.LIBRARY_FAMILIES
    before, after = _solved(full[:-1]), _solved(full)
    assert len(before) == len(after), "the price changed which draws are feasible"
    counts = [(pair_off_chord(b, 1), pair_off_chord(a, 1)) for b, a in zip(before, after)]
    assert all(a <= b for b, a in counts), counts
    assert sum(b for b, _a in counts) > sum(a for _b, a in counts), (
        f"no draw sounded an off-chord beat the price removed: the fixture proves nothing -- pick another seed {counts}")
    for b, a in zip(before, after):
        assert a.voices[0].midis == b.voices[0].midis, "the frozen subject moved"
