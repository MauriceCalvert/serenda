# Degree convention: 1-based (tonic=1, leading tone=7)

"""The exported GeneratedSubjectPair faithfully encodes the solver's pitches, and the
library fill stamps each pair's invertibility profile (design S5/S7/S8, S12).

Faithfulness: realising the exported (degrees, pitch_levels, alteration) through the
engine's own degrees_to_midi_with_octave (plus the alteration the engine applies
downstream) must reproduce the solver's certified-clean midi contour, so the pair the
compose path draws is the pair the solver proved legal.
"""

from fractions import Fraction

from common.domain import Note
from theory.harmony_scale import degrees_to_midi_with_octave
from counterpoint.frame import MODE_OCTAVE, MODE_PLAIN, SolveFrame
from counterpoint.library import fill_library
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve import solve_one
from tests.counterpoint.support import (
    detector_hard_faults, dominant_slot, make_frame, tonic_slot,
)


def _minor_frame(mode: str) -> SolveFrame:
    slots = (
        tonic_slot("Am", 9, Fraction(0), Fraction(1)),
        dominant_slot("Am", 4, frozenset({7}), Fraction(1), Fraction(2)),
    )
    return make_frame(key="Am", slots=slots, n_bars=2, invertibility=mode)


def _realise(degrees, pitch_levels, alterations, key, first_midi):
    """Reproduce the solver's absolute midi from the exported triple: pick the octave
    whose first note matches, then add the engine's downstream alteration."""
    for octave in range(0, 11):
        midis = degrees_to_midi_with_octave(
            degrees=degrees, pitch_levels=pitch_levels, home_key=key,
            opening_degree=degrees[0], opening_octave=octave,
        )
        if midis[0] + alterations[0] == first_midi:
            return [m + a for m, a in zip(midis, alterations)]
    return None


def check_export_reproduces_the_solvers_pitches() -> None:
    frame = _minor_frame(MODE_PLAIN)
    solved = solve_one(frame)
    assert solved is not None
    pair = to_generated_pair(solved)
    for v, (degrees, pls, line) in enumerate([
        (pair.subject_degrees, pair.subject_pitch_levels, solved.voices[0]),
        (pair.cs1_degrees, pair.cs1_pitch_levels, solved.voices[1]),
    ]):
        alts = (pair.subject_alteration if v == 0 else pair.cs1_alteration) or [0] * len(degrees)
        realised = _realise(degrees, pls, alts, pair.home_key, line.midis[0])
        assert realised == line.midis, (
            f"voice {v}: exported pair realises to {realised}, solver had {line.midis} -- "
            f"the exported degrees/pitch_levels/alteration do not encode the certified pitches"
        )


def check_realised_export_is_detector_clean() -> None:
    frame = _minor_frame(MODE_OCTAVE)
    solved = solve_one(frame)
    assert solved is not None
    pair = to_generated_pair(solved)
    notes: list[Note] = []
    for v, (degs, pls, line) in enumerate([
        (pair.subject_degrees, pair.subject_pitch_levels, solved.voices[0]),
        (pair.cs1_degrees, pair.cs1_pitch_levels, solved.voices[1]),
    ]):
        alts = (pair.subject_alteration if v == 0 else pair.cs1_alteration) or [0] * len(degs)
        realised = _realise(degs, pls, alts, pair.home_key, line.midis[0])
        onset = Fraction(0)
        durations = pair.subject_durations if v == 0 else pair.cs1_durations
        for midi, dur in zip(realised, durations):
            notes.append(Note(pitch=midi, onset=onset, duration=dur, voice=v, degree=1))
            onset += dur
    assert not detector_hard_faults(notes, frame), "the realised exported pair is not clean"


def check_library_fill_stamps_a_consistent_profile() -> None:
    """The fill returns pairs (no mode scalar, S12), each carrying its measured
    invertibility profile stamped by pair_export, and dedupes identical content. A
    small per-mode budget: the claim is the profile + dedup, not depth, and each fill
    solution is an optimisation solve over a corpus-rhythm draw."""
    import random
    pairs = fill_library(frame_for_mode=_minor_frame, per_mode_limit=3,
                         rng=random.Random(0))
    assert pairs, "the library fill produced nothing"
    seen: set[tuple] = set()
    for p in pairs:
        # The profile is a subset of the three interval numbers, internally consistent:
        # every certified distance carries its exchange shift, and no more.
        assert set(p.invertible_at) <= {8, 10, 12}, p.invertible_at
        assert {d for d, _ in p.inversion_shifts} == set(p.invertible_at), p
        key = (tuple(p.subject_degrees), tuple(p.subject_durations),
               tuple(p.cs1_degrees), tuple(p.cs1_durations))
        assert key not in seen, "fill_library must dedupe identical pair content"
        seen.add(key)
