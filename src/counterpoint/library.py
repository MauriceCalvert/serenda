"""The offline subject-library fill (design S7; the complex product, sg_engaging_subjects_solution.md 4.3).

The solver runs ONCE, inside the DCP subject search, to fill the subject library with
clean pairs. Composing later DRAWS a pair from the library and never runs the solver;
per-seed determinism is therefore not required. "Output everything legal" is realised
as filling the library with a diverse bounded sample of the legal set -- the acceptance
measure is coverage of the invertible-prize subset, not literal exhaustion.

The subject is COMPOSED (product A: the library composer, counterpoint.subject_library_compose, on the sweep;
the canons' counterpoint.gesture_compose on demand) and FROZEN; only its
countersubject is solved. The invertibility MODES are run as SOLVE CONSTRAINTS on that
countersubject to DIVERSIFY the fill (a triple solve yields octave-clamped pairs; a plain
solve yields wide-span ones), but a pair's invertibility is not READ OFF the mode it was
solved under. It is a property of the realised pitches, MEASURED once and STAMPED on the
pair by `pair_export` (counterpoint.certify, the single source of truth, settled
2026-08-19): the library's organising unit is that measured profile, not the linear mode
rank. Each mode contributes *per_mode_limit* bass-mix rhythm DRAWS solved to the
objective's best pitches (solve_complex.solve_frozen_subject); the conformance suites keep
the exact enumerate walk in solve.py.
"""

import random
from collections.abc import Callable

from common.domain import GeneratedSubjectPair, Subject
from counterpoint.frame import INVERTIBILITY_MODES, SolveFrame
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve_complex import solve_frozen_subject
from counterpoint.solve_layered import FrozenVoice


def _dedup_key(pair: GeneratedSubjectPair) -> tuple:
    # CS2 is part of the identity of a TRIPLE (design S8): two triples sharing S+CS1 but
    # differing in their third line are DISTINCT complexes, so the key carries cs2 too
    # (empty tuples for a 2-voice pair).
    return (
        tuple(pair.subject_degrees), tuple(pair.subject_durations),
        tuple(pair.cs1_degrees), tuple(pair.cs1_durations),
        tuple(pair.cs2_degrees or ()), tuple(pair.cs2_durations or ()),
    )


def fill_library(
    *,
    frame_for_mode: Callable[[str], SolveFrame],
    subject: Subject,
    per_mode_limit: int,
    rng: random.Random,
    restrike_max: int | None,
    price_class: bool,
    modes: tuple[str, ...] = INVERTIBILITY_MODES,
) -> list[GeneratedSubjectPair]:
    """Fill the library for one composed *subject*: FROZEN to voice 0, its countersubject is
    solved per invertibility mode (solve_complex.solve_frozen_subject) -- the subject is never
    bent for its countersubject -- and each survivor carries the invertibility profile
    pair_export stamped on it, with the subject's own zones, gesture and sounding. The same pair
    content can be solved under several modes; it is kept once (dedup by content -- the profile
    is a function of the pitches, identical across the modes that yield it). Each mode
    contributes *per_mode_limit* rhythm draws, each solved to the objective's best pitches. The
    answer type is DERIVED per pair inside to_generated_pair (tonal for a dominant-emphasising
    head, else real). *restrike_max* caps each countersubject's re-strikes (R1, the library sweep's
    LIBRARY_LINE_RESTRIKE_MAX; counterpoint.law_restrike); an imported subject's fill passes None. *price_class* prices
    the metric class in each solve (M3c.2: the library sweep True, an imported subject's fill False)."""
    seen: dict[tuple, GeneratedSubjectPair] = {}
    frozen: FrozenVoice = FrozenVoice(
        degrees=list(subject.degrees), durations=list(subject.durations),
        pitch_levels=list(subject.pitch_levels),
        alteration=list(subject.alteration) if subject.alteration is not None else None)
    for mode in modes:
        frame: SolveFrame = frame_for_mode(mode)
        assert frame.invertibility == mode, (
            f"frame_for_mode({mode!r}) returned a frame in mode {frame.invertibility!r}"
        )
        for solved in solve_frozen_subject(frame=frame, subject=frozen, rng=rng, limit=per_mode_limit,
                                           restrike_max=restrike_max, price_class=price_class):
            pair: GeneratedSubjectPair = to_generated_pair(solved=solved, subject=subject)
            seen.setdefault(_dedup_key(pair), pair)
    return list(seen.values())
