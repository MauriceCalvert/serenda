# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The frozen-subject COMPLEX (product B) solve: CS1 grown against a FROZEN composed subject.

Falsifiers (sg_engaging_subjects_solution.md 6, session 2): the frozen subject comes back
byte-for-byte -- the CS solve must NEVER alter it (a subject bent for its CS is the rut's second
cause); a feasible draw is a CLEAN, distinct countersubject (the hard laws); an invertibility
MODE stratifies the fill (an octave draw certifies at the octave); and the library fill stamps a
consistent profile on each pair and keeps identical content once.
"""
import dataclasses
import random
from fractions import Fraction
from types import SimpleNamespace

import pytest
from ortools.sat.python import cp_model

from common.constants import HEAD_RHYTHM_DISTINCTIVE, LIBRARY_LINE_RESTRIKE_MAX
from counterpoint.duration_window import default_window
from counterpoint.frame import MODE_OCTAVE, MODE_PLAIN, SolveFrame
from counterpoint.gesture_rhythm import RhythmSource
from counterpoint.law_audition_counterpoint import add_audition_counterpoint
from counterpoint.law_audition_exchange import add_audition_exchanges
from counterpoint.law_freeze import Seat
from counterpoint.law_close import closes, closing_chords
from counterpoint.library import fill_library
from counterpoint.pair_export import subject_zones, to_generated_pair
from counterpoint.solve_complex import solve_frozen_subject
from counterpoint.solve_layered import FrozenVoice
from counterpoint.subject_library_compose import compose_library_subject
from subject_generator.subject_dcp_bridge import resolve_slots, _solver_ranges


@pytest.mark.parametrize(("levels", "consonant", "legal"), [
    ([0, 3, 2, 1, 4, 3], True, True),
    ([0, 3, 4, 3], True, False),
    ([0, 1, 0, 4], True, False),
    ([0, 3, 2, 1], False, False),
])
def check_audition_constraint_rejects_unrecovered_leaps_and_dissonance(
    levels: list[int], consonant: bool, legal: bool,
) -> None:
    model = cp_model.CpModel()
    durations = [Fraction(1, 8)] * len(levels)
    moves = [0] + [b - a for a, b in zip(levels, levels[1:])]
    const = model.new_constant
    gm = SimpleNamespace(model=model, geom=SimpleNamespace(unit=durations[0]), frame=SimpleNamespace(metre=(4, 4)),
                         pos=[[], [const(level) for level in levels]])
    md = SimpleNamespace(up=[[], [const(int(d > 0)) for d in moves]],
                         moved=[[], [const(int(d != 0)) for d in moves]],
                         step_into=[[], [const(int(abs(d) == 1)) for d in moves]])
    vt = SimpleNamespace(consonant=[const(int(consonant))])
    add_audition_counterpoint(gm, vt, md, durations)
    assert (cp_model.CpSolver().solve(model) == cp_model.OPTIMAL) is legal


@pytest.mark.parametrize(("position", "valid"), [(0, True), (4, False)])
def check_named_audition_exchanges_are_both_consonant(position: int, valid: bool) -> None:
    model = cp_model.CpModel()
    frame = SimpleNamespace(clean_exchanges=(9, 11), key="C", metre=(4, 4))
    gm = SimpleNamespace(frame=frame, model=model, n_cells=1, geom=SimpleNamespace(unit=Fraction(1, 16)),
                         pos=[[], [model.new_constant(position)]])
    # E4. Moving C up by the two named diatonic distances yields E and G.
    # Moving G yields B and D, with D dissonant underneath the requested exchange order.
    subject = Seat(positions=(30,), midis=(64,), cell_midis=(64,))
    add_audition_exchanges(gm, subject=subject)
    assert (cp_model.CpSolver().solve(model) == cp_model.OPTIMAL) is valid


class _Brief:
    """The minimum surface _solver_ranges reads (the register-neutral domain by voice count and length)."""
    voice_count = 2
    subject_length_bars = 1


def _frozen_subject():
    """One legal 1-bar product-A subject (C major), and its FrozenVoice."""
    for cls in ("arpeggio", "resolved_leap", "scale"):
        for seed in range(1000, 1030):
            # A product-A subject for the complex solve is a LIBRARY row: the library composer's.
            s = compose_library_subject(cls=cls, metre=(4, 4), n_bars=1, home_key="C",
                                        opening_degree=1, rng=random.Random(seed),
                                        rhythm=RhythmSource(name="inventions", metre=(4, 4)),
                                        head_rhythm_policy=HEAD_RHYTHM_DISTINCTIVE)
            if s is not None:
                return s, FrozenVoice(
                    degrees=list(s.degrees), durations=list(s.durations),
                    pitch_levels=list(s.pitch_levels),
                    alteration=list(s.alteration) if s.alteration is not None else None)
    assert False, "no legal 1-bar product-A subject composed to freeze"


def _frame(invertibility: str) -> SolveFrame:
    return SolveFrame(
        metre=(4, 4), window=default_window(),
        slots=resolve_slots(home_key="C", skeleton=["I"], n_bars=1, metre=(4, 4)),
        voice_ranges=_solver_ranges(brief=_Brief()), n_bars=1, invertibility=invertibility)


def check_frozen_subject_is_never_altered() -> None:
    """THE Session-2 falsifier: the CS solve pins the subject; the exported voice 0 recovers the
    composed subject's degrees, contour and rhythm byte-for-byte, and voice 1 is a real, distinct CS."""
    subject, frozen = _frozen_subject()
    solved = solve_frozen_subject(frame=_frame(MODE_PLAIN), subject=frozen,
                                  rng=random.Random(42), limit=6, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
                                  price_class=False)
    assert solved, "the frozen-subject solve produced no feasible pair in 6 plain draws"
    s = solved[0]
    assert s.voices[0].degrees == frozen.degrees, "the CS solve ALTERED the frozen subject's degrees"
    assert s.voices[0].pitch_levels == frozen.pitch_levels, "the CS solve altered the subject contour"
    assert s.voices[0].durations == frozen.durations, "the CS solve altered the subject rhythm"
    pair = to_generated_pair(s)
    assert pair.subject_degrees == list(subject.degrees)
    assert pair.subject_pitch_levels == list(subject.pitch_levels)
    assert pair.cs1_degrees, "a complex pair must carry a countersubject"
    assert (pair.cs1_degrees, pair.cs1_pitch_levels) != (pair.subject_degrees, pair.subject_pitch_levels), (
        "the countersubject must be a distinct line, not a copy of the subject")


def check_octave_mode_pairs_certify_at_the_octave() -> None:
    """An OCTAVE-mode draw, when feasible, produces a pair the certifier reads as octave-invertible
    (8 in its stamped profile) -- the mode stratifies the complex library (solver == checker)."""
    _subject, frozen = _frozen_subject()
    solved = solve_frozen_subject(frame=_frame(MODE_OCTAVE), subject=frozen,
                                  rng=random.Random(42), limit=8, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
                                  price_class=False)
    for s in solved:
        pair = to_generated_pair(s)
        assert 8 in pair.invertible_at, (
            f"an octave-mode pair certified invertible_at {pair.invertible_at}, missing the octave")


def check_fill_library_carries_the_composed_subject_onto_every_pair() -> None:
    """A complex pair is its composed subject's own: the TRUTHFUL zones (not the head-length heuristic,
    so the answer and the answer-clean verdict read the real head), the gesture recipe, and the
    unaltered contour. The precondition makes the zone check bite: the heuristic would differ."""
    subject, _frozen = _frozen_subject()
    assert subject.zones != subject_zones(len(subject.degrees), head_notes=None), (
        "fixture: this subject's truthful zones equal the heuristic, so the zone check cannot bite")
    pairs = fill_library(frame_for_mode=_frame, per_mode_limit=6, rng=random.Random(42),
                         modes=(MODE_PLAIN,), subject=subject, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
                         price_class=False)
    assert pairs, "the complex fill produced no pair in 6 plain draws"
    for pair in pairs:
        assert pair.zones == subject.zones
        assert pair.gesture == subject.gesture
        assert pair.subject_pitch_levels == list(subject.pitch_levels)


def check_fill_library_stamps_a_consistent_profile_and_keeps_content_once() -> None:
    """The fill returns pairs (no mode scalar, S12), each carrying its measured invertibility profile
    stamped by pair_export, and keeps identical content once however many modes solve it. A small
    per-mode budget over every mode: the claim is the profile + dedup, not depth."""
    subject, _frozen = _frozen_subject()
    pairs = fill_library(frame_for_mode=_frame, per_mode_limit=3, rng=random.Random(0), subject=subject,
                         restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_class=False)
    assert pairs, "the library fill produced nothing"
    seen: set[tuple] = set()
    for p in pairs:
        # The profile is a subset of the three interval numbers, internally consistent:
        # every certified distance carries its exchange shift, and no more.
        assert set(p.invertible_at) <= {8, 10, 12}, p.invertible_at
        assert {d for d, _ in p.inversion_shifts} == set(p.invertible_at), p
        key = (tuple(p.subject_degrees), tuple(p.subject_durations),
               tuple(p.cs1_degrees), tuple(p.cs1_durations))
        assert key not in seen, "fill_library must keep identical pair content once"
        seen.add(key)


def check_export_refuses_a_subject_the_solve_did_not_pin() -> None:
    """FALSIFIABLE: pair_export asserts voice 0 IS the composed subject it is told about. Handing it a
    different subject -- a line the solve never froze -- is refused, never exported under the wrong
    zones and gesture."""
    subject, frozen = _frozen_subject()
    solved = solve_frozen_subject(frame=_frame(MODE_PLAIN), subject=frozen,
                                  rng=random.Random(42), limit=6, restrike_max=LIBRARY_LINE_RESTRIKE_MAX,
                                  price_class=False)
    assert solved, "the frozen-subject solve produced no feasible pair in 6 plain draws"
    last: int = subject.pitch_levels[-1] + 1
    other = dataclasses.replace(
        subject, pitch_levels=subject.pitch_levels[:-1] + (last,),
        degrees=subject.degrees[:-1] + (((last % 7) + 1),))
    with pytest.raises(AssertionError, match="ALTERED the composed subject"):
        to_generated_pair(solved[0], subject=other)


def check_every_countersubject_closes_with_its_subject() -> None:
    """THE CLOSE (2026-09-30): each solved CS1 strikes its last note with the subject's last note, holds it to
    the end, and the two final notes are two different notes of the home chord or IV (law_close)."""
    _subject, frozen = _frozen_subject()
    solved = solve_frozen_subject(frame=_frame(MODE_PLAIN), subject=frozen, rng=random.Random(7), limit=8,
                                  restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_class=False)
    assert solved, "the frozen-subject solve produced no feasible pair in 8 plain draws"
    for s in solved:
        assert s.voices[1].durations[-1] == frozen.durations[-1], "CS1 does not close with its subject"
        notes = s.to_notes()
        finals = [max((n for n in notes if n.voice == v), key=lambda n: n.onset) for v in (0, 1)]
        assert finals[0].onset == finals[1].onset
        final = _frame(MODE_PLAIN).slots[-1]
        chords = closing_chords(key=final.local_key, home=final.chord_pcs, subject_pc=finals[0].pitch % 12)
        assert closes((finals[0].pitch % 12, finals[1].pitch % 12), chords), [n.pitch for n in finals]
