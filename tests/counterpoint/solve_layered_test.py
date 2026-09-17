# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The layered CS2 solve produces admitted triples (design S8 sec 3, nvoice_cs2_source.md).

A gate/integration test: freeze a real octave-invertible S+CS1 (the committed minor
reference prize01_minor_s522), draw and solve CS2 against them, and assert the solver
yields a triple that is ADMITTED -- every pair octave-invertible AND the home register
order counterpoint-clean (the certifier oracle, midi.triple_demo.triple_capabilities).
Plus falsifiers: the freeze is EXACT (the frozen voices come back unchanged), the frozen pair keeps
its order and CS2 sits under both, an unsolved draw yields nothing (reject-on-infeasible, #0076), and
a frame whose voices do not share one range is refused.
"""

import random
from fractions import Fraction

import pytest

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
    """The minimum surface _solver_ranges reads (the register-neutral domain by voice count and length)."""
    voice_count = 3
    subject_length_bars = 1


def _frame(ranges: dict[int, tuple[int, int]]) -> SolveFrame:
    slots = _resolve_slots(home_key=_KEY, skeleton=["i"], n_bars=1, metre=_METRE)
    return SolveFrame(
        metre=_METRE, window=default_window(), slots=slots,
        voice_ranges=ranges, n_bars=1, n_voices=3,
    )


def _admitted(caps) -> bool:
    """Every pair octave-invertible (8 in its profile) AND the home order (0,1,2) clean."""
    all_octave = all(8 in caps.profiles[p].distances for p in ((0, 1), (0, 2), (1, 2)))
    return all_octave and (0, 1, 2) in caps.clean_orders


def check_layered_solve_yields_an_admitted_triple() -> None:
    ranges = _solver_ranges(brief=_Brief())
    frame = _frame(ranges)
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
    ranges = _solver_ranges(brief=_Brief())
    solved = solve_layered(
        frame=_frame(ranges), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=10,
    )
    assert solved, "the layered solve found nothing to check exactness against"
    for s in solved:
        assert s.voices[0].degrees == _SUBJECT.degrees
        assert s.voices[0].pitch_levels == _SUBJECT.pitch_levels
        assert s.voices[0].durations == _SUBJECT.durations
        assert s.voices[1].degrees == _CS1.degrees
        assert s.voices[1].pitch_levels == _CS1.pitch_levels
        assert s.voices[1].durations == _CS1.durations


def check_the_frozen_pair_keeps_its_order_and_cs2_sits_under_both() -> None:
    """The ordering seat (law_freeze): in every cell CS1 never sounds above S, and CS2 never above either
    -- the order the certifier's home arrangement reads. The harpsichord seat put this subject's S and
    CS1 on one hand's centre, crossed."""
    solved = solve_layered(
        frame=_frame(_solver_ranges(brief=_Brief())), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=4,
    )
    assert solved, "the layered solve found nothing to check the order of"
    for s in solved:
        notes = s.to_notes()
        lines = [[n for n in notes if n.voice == v] for v in range(3)]
        for upper, lower in ((0, 1), (0, 2), (1, 2)):
            for low in lines[lower]:
                over = [n.pitch for n in lines[upper]
                        if n.onset <= low.onset < n.onset + n.duration]
                assert all(low.pitch <= p for p in over), (
                    f"voice {lower} sounds {low.pitch} above voice {upper} at {low.onset}")


def check_an_unsolved_draw_yields_nothing(monkeypatch) -> None:
    """A draw the solver does not solve contributes nothing -- reject-on-infeasible keeps a 3-voice
    library to admitted triples (#0076). FALSIFIABLE: with no search budget every draw ends unsolved
    and the solve returns no triple, never a partial one."""
    import counterpoint.solve_layered as layered
    from ortools.sat.python import cp_model

    def no_budget() -> cp_model.CpSolver:
        solver = cp_model.CpSolver()
        solver.parameters.max_deterministic_time = 0.0
        return solver

    monkeypatch.setattr(layered, "max_solver", no_budget)
    solved = solve_layered(
        frame=_frame(_solver_ranges(brief=_Brief())), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=3,
    )
    assert solved == [], f"an unsolved draw returned {len(solved)} triples"


def check_a_frame_that_is_not_register_neutral_is_refused() -> None:
    """The per-hand bands this solve once took are refused: the voices must share one range."""
    lo, hi = _solver_ranges(brief=_Brief())[0]
    with pytest.raises(AssertionError, match="ONE shared register-neutral range"):
        solve_layered(frame=_frame({0: (lo, hi), 1: (lo, hi), 2: (lo, hi - 12)}), subject=_SUBJECT, cs1=_CS1,
                      distances=(7, 7), rng=random.Random(1000), limit=1)
