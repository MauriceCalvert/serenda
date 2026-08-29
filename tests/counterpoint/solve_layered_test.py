# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The layered CS2 solve produces admitted triples (design S8 sec 3, nvoice_cs2_source.md).

A gate/integration test: freeze a real octave-invertible S+CS1 (the committed minor
reference prize01_minor_s522), draw and solve CS2 against them, and assert the solver
yields a triple that is ADMITTED -- every pair octave-invertible AND the home register
order counterpoint-clean (the certifier oracle, midi.triple_demo.triple_capabilities).
Plus falsifiers: the freeze is EXACT (the frozen voices come back unchanged), and an
impossible seating yields nothing (reject-on-infeasible, #0076).
"""

import random
from fractions import Fraction

from counterpoint.duration_window import default_window
from counterpoint.frame import SolveFrame
from counterpoint.pair_export import to_generated_pair
from counterpoint.solve_layered import FrozenVoice, solve_layered
from midi.triple_demo import triple_capabilities
from subject_generator.subject_dcp_bridge import _resolve_slots, _solver_ranges

# The committed minor reference S+CS1 (data/counterpoint/subjects/cs2_reference/
# prize01_minor_s522.yaml) -- a certified octave-invertible pair (S x CS1 at [8, 12]).
_KEY = "Am"
_METRE = (4, 4)
_SUBJECT = FrozenVoice(
    degrees=[1, 4, 5, 3, 6, 7, 1, 7, 6, 5, 6, 7, 1],
    durations=[Fraction(s) for s in
               ("1/8", "1/16", "1/16", "1/16", "1/16", "1/16", "1/8",
                "1/16", "1/16", "1/8", "1/16", "1/16", "1/16")],
    pitch_levels=[0, -4, -3, -5, -2, -1, 0, -1, -2, -3, -2, -1, 0],
)
_CS1 = FrozenVoice(
    degrees=[1, 2, 3, 5, 6, 5, 6, 7, 6, 5],
    durations=[Fraction(s) for s in
               ("1/8", "1/16", "1/16", "1/8", "1/8", "1/8", "1/16", "1/8", "1/16", "1/8")],
    pitch_levels=[0, 1, 2, 4, 5, 4, 5, 6, 5, 4],
)


class _Brief:
    """The minimum surface _solver_ranges reads (keyboard scoring by voice_count)."""
    voice_count = 3


def _frame(ranges: dict[int, tuple[int, int]], max_leap: dict[int, int]) -> SolveFrame:
    slots = _resolve_slots(home_key=_KEY, skeleton=["i"], n_bars=1, metre=_METRE)
    return SolveFrame(
        metre=_METRE, window=default_window(), slots=slots,
        voice_ranges=ranges, voice_max_leap=max_leap, n_bars=1, n_voices=3,
    )


def _admitted(caps) -> bool:
    """Every pair octave-invertible (8 in its profile) AND the home order (0,1,2) clean."""
    all_octave = all(8 in caps.profiles[p].distances for p in ((0, 1), (0, 2), (1, 2)))
    return all_octave and (0, 1, 2) in caps.clean_orders


def check_layered_solve_yields_an_admitted_triple() -> None:
    ranges, max_leap = _solver_ranges(brief=_Brief())
    frame = _frame(ranges, max_leap)
    solved = solve_layered(
        frame=frame, subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=10,
    )
    assert solved, "the layered CS2 solve produced no feasible triple in 10 draws"
    caps = [triple_capabilities(pair=to_generated_pair(s), key=_KEY, metre=_METRE)
            for s in solved]
    assert any(_admitted(c) for c in caps), (
        "no draw yielded an ADMITTED triple (all pairs octave-invertible + home order "
        f"clean); pair profiles were {[dict(sorted((p, prof.distances) for p, prof in c.profiles.items())) for c in caps]}"
    )


def check_frozen_voices_are_exact() -> None:
    """S and CS1 come back byte-for-byte: the freeze pins their realised pitch, so the
    solved voices 0/1 recover the committed degrees, contour and rhythm unchanged."""
    ranges, max_leap = _solver_ranges(brief=_Brief())
    solved = solve_layered(
        frame=_frame(ranges, max_leap), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=1,
    )
    assert solved, "the layered solve found nothing to check exactness against"
    s = solved[0]
    assert s.voices[0].degrees == _SUBJECT.degrees
    assert s.voices[0].pitch_levels == _SUBJECT.pitch_levels
    assert s.voices[0].durations == _SUBJECT.durations
    assert s.voices[1].degrees == _CS1.degrees
    assert s.voices[1].pitch_levels == _CS1.pitch_levels
    assert s.voices[1].durations == _CS1.durations


def check_impossible_seating_yields_nothing() -> None:
    """CS2's band placed just ABOVE the subject's compass (still a valid register): CS2 is
    forced higher than S and CS1 at every cell, so no-crossing (CS2 is the lowest line)
    cannot hold and every draw is infeasible. The solve rejects the survivor -- the
    reject-on-infeasible that keeps a 3-voice library to admitted triples (#0076)."""
    ranges, max_leap = _solver_ranges(brief=_Brief())
    # Swap the subject (top band) into the bottom band and CS2 into the top band, so the
    # frozen subject seats BELOW CS2 everywhere -- no-crossing (CS2 is meant to be the
    # lowest line) cannot hold, and both bands stay valid registers.
    bad = {0: ranges[2], 1: ranges[1], 2: ranges[0]}
    solved = solve_layered(
        frame=_frame(bad, max_leap), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=3,
    )
    assert solved == [], (
        f"a CS2 band above the subject must make no-crossing infeasible, but the solve "
        f"returned {len(solved)} triples"
    )
