"""F4b fixtures: the computed walking / filler attack grids (FD-10) and the
heterogeneous-grid joint solve (the executor structural turn-on,
docs/Tier3_Design/contrapuntal_function_model.md sections 3.4-3.5).

The load-bearing claims, each falsifiable:

  * a lead contribution carries grid_positions identical to `_build_grid` on the
    voice's own rhythm_grid (the joint solve now reads grids from the realiser's
    single build -- a drift in onsets / durations shows here);
  * walking computes a DENSER steady grid at the metre beat unit; filler a
    SPARSER grid that re-articulates only on a harmonic change (FD-10, D005);
  * every structural knot survives the computed grid -- an off-beat knot the beat
    grid would miss is unioned in (remove the union and `_foundation_grid`'s
    coverage assert fires, so this test raises);
  * without a harmonic grid the foundation realisers fall back to the homogeneous
    shared grid (the F3 cost-shape contract);
  * a heterogeneous-grid joint solve (lead + follower + filler) is feasible,
    returns each voice's realised grid, and the foundation voice's degrees align
    with its sparse grid.
"""
from __future__ import annotations

from fractions import Fraction

from common.constants import (
    FILLER_FUNCTION,
    FOLLOWER_FUNCTION,
    LEAD_FUNCTION,
    WALKING_FUNCTION,
)
from common.domain import HarmonicGrid, HarmonicSlot
from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    load_solver_config,
    solve_episode_joint,
)
from episode.function_realisers import RealiseRequest, realise
from episode.solver_types import _build_grid

_TRIAD: frozenset[int] = frozenset({1, 3, 5})
_DOM: frozenset[int] = frozenset({5, 7, 2})


def _hgrid() -> HarmonicGrid:
    """Two slots over [0, 2): I on [0, 1), V on [1, 2), C-major frame."""
    return HarmonicGrid(slots=(
        HarmonicSlot(
            start=Fraction(0), end=Fraction(1), local_key="C", function="T",
            numeral="I", root_pc=0, chord_pcs=frozenset({0, 4, 7}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
        HarmonicSlot(
            start=Fraction(1), end=Fraction(2), local_key="C", function="D",
            numeral="V", root_pc=7, chord_pcs=frozenset({7, 11, 2}),
            raised_natural_pcs=frozenset(), is_dominant_prep=False,
        ),
    ))


def _v(
    *, grid: list[tuple[Fraction, Fraction]], od: int, octave: int,
    chord: frozenset[int] | None = _TRIAD, final_pl: int = 0,
    kw: int = 0, kpull: float = 0.0, soft_last: bool = False,
) -> PairVoiceInput:
    knots = [
        EpisodeKnot(onset=grid[0][0], degree=od, pitch_level=0),
        EpisodeKnot(onset=grid[-1][0], degree=od, pitch_level=final_pl),
    ]
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots, pl_low=-5, pl_high=6,
        opening_degree=od, is_above=True, base_pos=octave * 7 + (od - 1),
        chord_tones_per_beat=([chord for _ in grid] if chord is not None else None),
        knot_window=kw, knot_pull=kpull, knot_soft_last=soft_last, final_pl=final_pl,
    )


def _quarters(n: int) -> list[tuple[Fraction, Fraction]]:
    return [(Fraction(i, 4), Fraction(1, 4)) for i in range(n)]


def _halves(n: int) -> list[tuple[Fraction, Fraction]]:
    return [(Fraction(i, 2), Fraction(1, 2)) for i in range(n)]


def _req(v: PairVoiceInput, **kw) -> RealiseRequest:
    return RealiseRequest(
        voice=v, metre=(4, 4), mode="major", config=load_solver_config(), **kw,
    )


# ---------------------------------------------------------------------------
# grid_positions: the realiser's single grid build the joint solve reads
# ---------------------------------------------------------------------------


def check_lead_grid_positions_equal_build_grid() -> None:
    v = _v(grid=_quarters(8), od=1, octave=2)
    c = realise(function=LEAD_FUNCTION, request=_req(v))
    ref = _build_grid(
        rhythm_grid=v.rhythm_grid, knots=v.knots, metre=(4, 4),
        chord_tones_per_beat=v.chord_tones_per_beat,
        leading_tone_per_beat=v.leading_tone_per_beat,
    )
    assert c.grid == tuple(v.rhythm_grid)
    assert [(g.onset, g.duration) for g in c.grid_positions] == [
        (g.onset, g.duration) for g in ref
    ]


# ---------------------------------------------------------------------------
# Computed grids (FD-10)
# ---------------------------------------------------------------------------


def check_walking_grid_is_a_denser_beat_pulse() -> None:
    v = _v(grid=_halves(4), od=1, octave=1)  # input: 4 half-notes over [0, 2)
    c = realise(
        function=WALKING_FUNCTION,
        request=_req(v, harmonic_grid=_hgrid(), frame_key="C"),
    )
    onsets = [o for o, _d in c.grid]
    assert onsets == [Fraction(i, 4) for i in range(7)], onsets  # beat unit 1/4
    assert len(c.grid) > len(v.rhythm_grid)
    assert onsets[0] == Fraction(0) and onsets[-1] == Fraction(3, 2)


def check_filler_grid_re_articulates_on_harmonic_change() -> None:
    v = _v(grid=_quarters(8), od=1, octave=1)  # input: 8 quarters over [0, 2)
    c = realise(
        function=FILLER_FUNCTION,
        request=_req(v, harmonic_grid=_hgrid(), frame_key="C"),
    )
    onsets = [o for o, _d in c.grid]
    # the lone harmonic change at 1, plus the boundaries (0 and the last onset).
    assert onsets == [Fraction(0), Fraction(1), Fraction(7, 4)], onsets
    assert len(c.grid) < len(v.rhythm_grid)


def check_off_beat_knot_survives_the_computed_grid() -> None:
    """The knot/boundary union covers a knot off the beat grid (1/8). Remove the
    union and `_foundation_grid`'s coverage assert fires -> realise() raises ->
    this test fails: the falsifiable guard for the union."""
    grid = [(Fraction(0), Fraction(1, 8)), (Fraction(1, 8), Fraction(7, 8)),
            (Fraction(1), Fraction(1))]
    knots = [EpisodeKnot(onset=Fraction(0), degree=1, pitch_level=0),
             EpisodeKnot(onset=Fraction(1, 8), degree=3, pitch_level=2),
             EpisodeKnot(onset=Fraction(1), degree=1, pitch_level=0)]
    v = PairVoiceInput(
        rhythm_grid=grid, knots=knots, pl_low=-5, pl_high=6, opening_degree=1,
        is_above=True, base_pos=7, chord_tones_per_beat=[_TRIAD for _ in grid])
    c = realise(
        function=WALKING_FUNCTION,
        request=_req(v, harmonic_grid=_hgrid(), frame_key="C"),
    )
    assert Fraction(1, 8) in {o for o, _d in c.grid}


def check_foundation_falls_back_to_homogeneous_without_a_harmonic_grid() -> None:
    v = _v(grid=_quarters(8), od=1, octave=1)
    for fn in (WALKING_FUNCTION, FILLER_FUNCTION):
        c = realise(function=fn, request=_req(v))
        assert c.grid == tuple(v.rhythm_grid), fn


# ---------------------------------------------------------------------------
# The heterogeneous-grid joint solve
# ---------------------------------------------------------------------------


def check_heterogeneous_joint_solve_is_feasible_and_returns_grids() -> None:
    voices = [
        _v(grid=_quarters(8), od=1, octave=2, chord=_TRIAD),                 # top lead
        _v(grid=_quarters(8), od=5, octave=1, chord=_DOM),                   # mid follower
        _v(grid=_quarters(8), od=1, octave=0, chord=_TRIAD,                  # bass filler
           kw=4, kpull=0.5, soft_last=True),
    ]
    res = solve_episode_joint(
        voices=voices, metre=(4, 4), mode="major",
        phrase_position_start=0.1, phrase_position_end=0.95,
        functions=[LEAD_FUNCTION, FOLLOWER_FUNCTION, FILLER_FUNCTION],
        tessitura_targets=[16, 9, 1],
        harmonic_grid=_hgrid(), frame_key="C",
    )
    assert res is not None, "heterogeneous joint solve infeasible"
    lead, foll, fill = res
    assert lead.grid == tuple(voices[0].rhythm_grid)
    assert foll.grid == tuple(voices[1].rhythm_grid)
    assert fill.grid is not None and len(fill.grid) < len(voices[2].rhythm_grid)
    assert len(fill.degrees) == len(fill.grid) == len(fill.pitch_levels)


if __name__ == "__main__":
    for name, fn in sorted(globals().items()):
        if name.startswith("check_") and callable(fn):
            fn()
    print("F4b REALISER/SOLVE TESTS PASS")
