# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.

"""The layered CS2 solve produces admitted triples (design S8 sec 3, nvoice_cs2_source.md).

A gate/integration test: freeze a real octave-invertible S+CS1 (the committed minor
reference prize01_minor_s522), draw and solve CS2 against them, and assert the solver
yields a triple that is ADMITTED -- every pair octave-invertible AND the home register
order counterpoint-clean (the certifier oracle, midi.triple_demo.triple_capabilities).
Plus falsifiers: the freeze is EXACT (the frozen voices come back unchanged), the frozen pair keeps
its order and CS2 sits under both, an unsolved draw yields nothing (reject-on-infeasible, #0076),
a frame whose voices do not share one range is refused, and a CS2 in beat octaves with the subject is
refused by the new pairs' laws (W4).
"""

import random
from fractions import Fraction

import pytest


from tests.scoring_free_faults import scoring_free_faults
# The checker on the scoring-free pair input (checker.pair_scope): these fixtures carry no scoring. Aliased:
# pytest collects check_* names.
_check_piece = scoring_free_faults
from common.constants import LIBRARY_LINE_RESTRIKE_MAX
from common.domain import Note
from counterpoint.duration_window import default_window
from counterpoint.frame import VOICE_CS2, SolveFrame
from counterpoint.melodic import build_melodic
from counterpoint.model_grid import build_grid
from counterpoint.pair_export import to_generated_pair
from counterpoint.law_close import closes, closing_chords
from counterpoint.solve_layered import FrozenVoice, solve_layered
from midi.triple_demo import triple_capabilities
from subject_generator.subject_dcp_bridge import resolve_slots, _solver_ranges
from tests.counterpoint.support import cells_from_notes, feasible, pin_realised, tonic_slot

# The committed minor reference S+CS1 (data/counterpoint/subjects/cs2_reference/
# prize01_minor_s522.yaml) -- a certified octave-invertible pair (S x CS1 at [8, 12]) -- with CS1's last
# quaver E split into E then C, so CS1 closes WITH the subject's last semiquaver (2026-09-30) on a sixth.
# The reference as committed, whose CS1 outlasts the subject's last attack, is _CS1_UNCLOSED.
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
    degrees=[1, 2, 3, 5, 6, 5, 6, 7, 6, 5, 3],
    durations=[Fraction(s) for s in
               ("1/8", "1/16", "1/16", "1/8", "1/8", "1/8", "1/16", "1/8", "1/16", "1/16", "1/16")],
    pitch_levels=[0, 1, 2, 4, 5, 4, 5, 6, 5, 4, 2],
)
_CS1_UNCLOSED = FrozenVoice(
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
    slots = resolve_slots(home_key=_KEY, skeleton=["i"], n_bars=1, metre=_METRE)
    return SolveFrame(
        metre=_METRE, window=default_window(), slots=slots,
        voice_ranges=ranges, n_bars=1, n_voices=3,
    )


def _admitted(caps) -> bool:
    """Every pair octave-invertible (8 in its profile) AND the home order (0,1,2) clean."""
    all_octave = all(8 in caps.profiles[p].distances for p in ((0, 1), (0, 2), (1, 2)))
    return all_octave and (0, 1, 2) in caps.clean_orders


# CS2's rhythm ANSWERS the subject and keeps clear of CS1 (counterpoint.rhythm_answer, 2026-10-04): fewer of its draws
# invert at the octave against this one fixture subject, so it takes more of them to reach an admitted triple (the
# frame's own yield, 28 of 48 layered survivors admitted, was measured on a 48-unit trial sweep).
_DRAWS: int = 24


def check_layered_solve_yields_an_admitted_triple() -> None:
    ranges = _solver_ranges(brief=_Brief())
    frame = _frame(ranges)
    solved = solve_layered(
        frame=frame, subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=_DRAWS, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False,
    )
    assert solved, f"the layered CS2 solve produced no feasible triple in {_DRAWS} draws"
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
        rng=random.Random(1000), limit=10, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False,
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
        rng=random.Random(1000), limit=4, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False,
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

    import counterpoint.solve_class as priced  # the draw is solved there (solve_lexicographic)
    monkeypatch.setattr(priced, "max_solver", no_budget)
    solved = solve_layered(
        frame=_frame(_solver_ranges(brief=_Brief())), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=3, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False,
    )
    assert solved == [], f"an unsolved draw returned {len(solved)} triples"


def check_a_frame_that_is_not_register_neutral_is_refused() -> None:
    """The per-hand bands this solve once took are refused: the voices must share one range."""
    lo, hi = _solver_ranges(brief=_Brief())[0]
    with pytest.raises(AssertionError, match="ONE shared register-neutral range"):
        solve_layered(frame=_frame({0: (lo, hi), 1: (lo, hi), 2: (lo, hi - 12)}), subject=_SUBJECT, cs1=_CS1,
                      distances=(7, 7), rng=random.Random(1000), limit=1,
                      restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False)


# W4: a pinned triple in 2/4 quarters whose CS2 makes CONTRARY beat octaves with the subject -- S C5 -> G5
# over CS2 C4 -> G3, an octave then two octaves -- while CS1 (E4 -> B3) runs in thirds over CS2 and sixths
# under S, so the (1,2) pair and the unconstrained frozen (0,1) pair are clean and only (0,2) is dirty.
_OCTAVE_TRIPLE: dict[int, list[int]] = {0: [72, 79], 1: [64, 59], VOICE_CS2: [60, 55]}


def _pinned_triple_model():
    """The layered solve's grid for the pinned triple, carrying only the new pairs' terms (the laws under
    test); the rhythm and span draws are not in play, every voice is pinned."""
    frame = SolveFrame(metre=(2, 4), window=default_window(),
                       slots=(tonic_slot("C", 0, Fraction(0), Fraction(1, 2)),),
                       voice_ranges={v: (55, 84) for v in range(3)}, n_bars=1, n_voices=3)
    gm = build_grid(frame=frame)
    for v, midis in _OCTAVE_TRIPLE.items():
        pin_realised(gm, v, cells_from_notes([Fraction(1, 4)] * 2, midis, gm.geom.unit, gm.n_cells))
    return gm


def check_a_cs2_in_beat_octaves_with_the_subject_is_refused(monkeypatch) -> None:
    """The checker names the (0,2) beat octave and nothing else of the class; the new pairs' laws refuse the
    triple; with add_beat_octaves disarmed in solve_layered the same triple is admitted, so the refusal is
    that registration's and no other law's (the falsifier)."""
    import counterpoint.solve_layered as layered

    notes = [Note(pitch=m, onset=Fraction(i, 4), duration=Fraction(1, 4), voice=v, degree=1)
             for v, midis in _OCTAVE_TRIPLE.items() for i, m in enumerate(midis)]
    octaves = [f.voices for f in _check_piece(notes, metre=(2, 4)) if f.kind == "beat_octaves"]
    assert octaves == [(0, VOICE_CS2)], f"the fixture's beat octaves are {octaves}, not the (0,2) pair alone"

    armed = _pinned_triple_model()
    layered._new_pair_terms(gm=armed, md=build_melodic(gm=armed), distances=(7, 7))
    assert not feasible(armed), "the layered solve's new pairs admitted a CS2 in beat octaves with the subject"

    monkeypatch.setattr(layered, "add_beat_octaves", lambda **_kw: None)
    disarmed = _pinned_triple_model()
    layered._new_pair_terms(gm=disarmed, md=build_melodic(gm=disarmed), distances=(7, 7))
    assert feasible(disarmed), (
        "the triple is refused even without add_beat_octaves: another law rejects it, so the fixture "
        "does not test the beat-octave registration")


def check_a_cs1_that_does_not_close_is_refused() -> None:
    """A 2-voice frame swept before the close (2026-09-30) carries a CS1 that outlasts its subject's last attack;
    layering CS2 on it cannot close the triple, so it is refused naming the re-sweep."""
    with pytest.raises(AssertionError, match="does not close with its subject"):
        solve_layered(frame=_frame(_solver_ranges(brief=_Brief())), subject=_SUBJECT, cs1=_CS1_UNCLOSED,
                      distances=(7, 7), rng=random.Random(1000), limit=1, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False)


def check_every_cs2_closes_with_the_subject_on_a_complete_triad() -> None:
    """THE CLOSE (2026-09-30): CS2 strikes its last note with the subject's and CS1's, and the three final
    notes are the home chord or IV, complete (law_close)."""
    solved = solve_layered(
        frame=_frame(_solver_ranges(brief=_Brief())), subject=_SUBJECT, cs1=_CS1, distances=(7, 7),
        rng=random.Random(1000), limit=10, restrike_max=LIBRARY_LINE_RESTRIKE_MAX, price_shadow=False,
    )
    assert solved, "the layered solve found no closing triple in 10 draws"
    for s in solved:
        assert s.voices[2].durations[-1] == _SUBJECT.durations[-1], "CS2 does not close with its subject"
        notes = s.to_notes()
        finals = [max((n for n in notes if n.voice == v), key=lambda n: n.onset) for v in range(3)]
        assert len({n.onset for n in finals}) == 1
        final = _frame(_solver_ranges(brief=_Brief())).slots[-1]
        chords = closing_chords(key=final.local_key, home=final.chord_pcs, subject_pc=finals[0].pitch % 12)
        assert closes(tuple(n.pitch % 12 for n in finals), chords), [n.pitch for n in finals]
