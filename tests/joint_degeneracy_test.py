"""F4a degeneracy guard: `solve_episode_joint` must stay BYTE-IDENTICAL when
its per-voice domain + melodic cost are re-sourced from the function realisers
(every co-equal contender realised as `lead`, the unrestricted thematic cost
that is today's `_voice_melodic_cost`).

The GOLDENS below were captured from the PRE-F4a `solve_episode_joint` (the
column-synchronous solve that open-coded its grids/costs). The reworked solve --
which now consumes realiser `VoiceContribution`s on the same merged event
timeline -- must reproduce them exactly. A divergence (a wrong index, a dropped
term, an order change) shifts a pitch level or the cost and fails here. This is
the design's mandated degeneracy guard (section 3.5): the homogeneous-grid path
is provably the old path.

Falsifiability: perturb any realiser cost term, or break the re-sourcing, and a
golden moves -> this fails. The goldens are not hand-written; they are the
machine's own pre-rework output.
"""
from __future__ import annotations

from fractions import Fraction

from episode.episode_solver import EpisodeKnot, PairVoiceInput, solve_episode_joint

_TRIAD: frozenset[int] = frozenset({1, 3, 5})
_DOM: frozenset[int] = frozenset({5, 7, 2})


def _v(
    *, n: int, od: int, octave: int,
    chord: frozenset[int] | None = None, lt: int | None = None,
    fig: list[int | None] | None = None, low: int = -4, high: int = 5,
    kw: int = 0, kpull: float = 0.0, soft_last: bool = False,
    final_deg: int = 1, final_pl: int = 0, is_above: bool = True,
    apex: int = 4, apex_pos: float = 0.65,
) -> PairVoiceInput:
    grid: list[tuple[Fraction, Fraction]] = [
        (Fraction(i, 4), Fraction(1, 4)) for i in range(n)
    ]
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=od, pitch_level=0),
        EpisodeKnot(onset=Fraction(n - 1, 4), degree=final_deg, pitch_level=final_pl),
    ]
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots, pl_low=low, pl_high=high,
        opening_degree=od, is_above=is_above, base_pos=octave * 7 + (od - 1),
        chord_tones_per_beat=([chord for _ in range(n)] if chord is not None else None),
        leading_tone_per_beat=([lt for _ in range(n)] if lt is not None else None),
        figure_targets=fig, contour_apex=apex, contour_apex_pos=apex_pos,
        knot_window=kw, knot_pull=kpull, knot_soft_last=soft_last, final_pl=final_pl,
    )


def _fixtures() -> dict[str, list[PairVoiceInput]]:
    return {
        "plain3": [
            _v(n=8, od=1, octave=2),
            _v(n=8, od=5, octave=1),
            _v(n=8, od=1, octave=1),
        ],
        "chordy3": [
            _v(n=8, od=1, octave=2, chord=_TRIAD, lt=7, apex=5, apex_pos=0.6),
            _v(n=8, od=5, octave=1, chord=_DOM, fig=[None, 1, 2, 1, 0, -1, 2, None]),
            _v(n=8, od=1, octave=1, chord=_TRIAD, kw=4, kpull=0.5, soft_last=True),
        ],
        "pair2": [
            _v(n=6, od=1, octave=2, chord=_TRIAD),
            _v(n=6, od=1, octave=1, chord=_TRIAD, kw=2, kpull=0.4, soft_last=True),
        ],
        "wide3": [
            _v(n=10, od=3, octave=2, chord=_TRIAD, low=-6, high=7, apex=6),
            _v(n=10, od=1, octave=1, chord=_DOM, lt=7),
            _v(n=10, od=5, octave=0, chord=_TRIAD, kw=4, kpull=0.5, soft_last=True, final_deg=5),
        ],
    }


# Captured from the PRE-F4a solve_episode_joint (pitch_levels per voice, cost).
_GOLDENS: dict[str, tuple[tuple[tuple[int, ...], ...], float]] = {
    "plain3": (((0, 5, 4, 3, 5, 4, 3, 0), (0, -1, 0, 1, 3, 2, 1, 0), (0, -2, -1, -2, -4, -3, -2, 0)), 304.46428571428567),
    "chordy3": (((0, 3, 2, 3, 3, 2, 3, 0), (0, 1, 0, 1, 0, -1, 1, 0), (0, -4, -3, -4, -3, -2, -4, -3)), 321.1428571428571),
    "pair2": (((0, 3, 2, 1, 1, 0), (0, 1, 2, 3, 0, 1)), 21.074999999999996),
    "wide3": (((0, 1, 2, 3, 5, 4, 4, 3, 2, 0), (0, 1, 2, 3, 5, 4, 5, 3, 4, 0), (0, -1, -2, -3, -4, -2, -3, -1, -2, -3)), 213.61111111111111),
}


def _run(name: str, voices: list[PairVoiceInput]):
    res = solve_episode_joint(
        voices=voices, metre=(4, 4), mode="major",
        phrase_position_start=0.1, phrase_position_end=0.95,
    )
    assert res is not None, f"{name}: joint solve unexpectedly infeasible"
    pls = tuple(tuple(r.pitch_levels) for r in res)
    cost = res[0].total_cost
    return pls, cost


def check_joint_solve_is_byte_identical_after_realiser_resourcing() -> None:
    fixtures = _fixtures()
    for name, golden in _GOLDENS.items():
        pls, cost = _run(name, fixtures[name])
        assert pls == golden[0], f"{name}: pitch levels diverged\n got {pls}\n want {golden[0]}"
        assert cost == golden[1], f"{name}: cost diverged: {cost} != {golden[1]}"


if __name__ == "__main__":
    check_joint_solve_is_byte_identical_after_realiser_resourcing()
    print("DEGENERACY GUARD PASS: solve_episode_joint byte-identical after F4a")
