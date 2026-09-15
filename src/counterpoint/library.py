"""The offline subject-library fill (design S7).

The solver runs ONCE, inside the DCP subject search, to fill the subject library with
clean pairs. Composing later DRAWS a pair from the library and never runs the solver;
per-seed determinism is therefore not required. "Output everything legal" is realised
as filling the library with a diverse bounded sample of the legal set -- the acceptance
measure is coverage of the invertible-prize subset, not literal exhaustion.

The invertibility MODES are run as SOLVE CONSTRAINTS to DIVERSIFY the fill (a triple
solve yields octave-clamped pairs; a plain solve yields wide-span ones), but a pair's
invertibility is no longer READ OFF the mode it was solved under. It is a property of
the realised pitches, MEASURED once and STAMPED on the pair by `pair_export`
(counterpoint.certify, the single source of truth, settled 2026-08-19): the library's
organising unit is that measured profile, not the linear mode rank. Each mode
contributes *per_mode_limit* corpus-rhythm DRAWS solved to the objective's best pitches
(solve.solve_drawn, design S11.11); the conformance suites keep the exact enumerate walk
in solve.py.
"""

import random
from collections.abc import Callable

from common.domain import GeneratedSubjectPair, Subject
from counterpoint.frame import INVERTIBILITY_MODES, SolveFrame
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve import solve_drawn
from counterpoint.solve_complex import solve_frozen_subject
from counterpoint.solve_layered import FrozenVoice


def _dedup_key(pair: GeneratedSubjectPair) -> tuple:
    # CS2 is part of the identity of a TRIPLE (design S8): two triples sharing S+CS1 but
    # differing in their third line are DISTINCT complexes, so the key carries cs2 too
    # (empty tuples for a 2-voice pair -- byte-identical dedup for the 2-voice library).
    return (
        tuple(pair.subject_degrees), tuple(pair.subject_durations),
        tuple(pair.cs1_degrees), tuple(pair.cs1_durations),
        tuple(pair.cs2_degrees or ()), tuple(pair.cs2_durations or ()),
    )


def fill_library(
    frame_for_mode: Callable[[str], SolveFrame],
    per_mode_limit: int,
    rng: random.Random,
    modes: tuple[str, ...] = INVERTIBILITY_MODES,
    subject: Subject | None = None,
) -> list[GeneratedSubjectPair]:
    """Fill the library by solving each invertibility mode and collecting its survivors,
    each carrying the invertibility profile pair_export stamped on it. The same pair
    content can be solved under several modes; it is kept once (dedup by content -- the
    profile is a function of the pitches, identical across the modes that yield it). Each
    mode contributes *per_mode_limit* corpus-rhythm draws, each solved to the objective's best
    pitches. The answer type is DERIVED per pair inside to_generated_pair (tonal for a
    dominant-emphasising head, else real).

    When *subject* is given (a composed product-A Subject, the COMPLEX product B,
    sg_engaging_subjects_solution.md 4.3), that subject is FROZEN to voice 0 and only CS1 is solved
    per mode (solve_complex.solve_frozen_subject) -- the subject is never bent for its
    countersubject -- and each exported pair carries the subject's own zones, gesture and sounding
    (pair_export). When it is None the joint S+CS solve fills (solve_drawn), byte-identical."""
    seen: dict[tuple, GeneratedSubjectPair] = {}
    frozen: FrozenVoice | None = None if subject is None else FrozenVoice(
        degrees=list(subject.degrees), durations=list(subject.durations),
        pitch_levels=list(subject.pitch_levels),
        alteration=list(subject.alteration) if subject.alteration is not None else None)
    for mode in modes:
        frame: SolveFrame = frame_for_mode(mode)
        assert frame.invertibility == mode, (
            f"frame_for_mode({mode!r}) returned a frame in mode {frame.invertibility!r}"
        )
        solved_pairs = (
            solve_frozen_subject(frame=frame, subject=frozen, rng=rng, limit=per_mode_limit)
            if frozen is not None
            else solve_drawn(frame=frame, limit=per_mode_limit, rng=rng)
        )
        for solved in solved_pairs:
            pair: GeneratedSubjectPair = to_generated_pair(solved=solved, subject=subject)
            seen.setdefault(_dedup_key(pair), pair)
    return list(seen.values())
