"""Falsifiable tests for the joint N-voice episode solver (approach A, #0081).

`solve_episode_joint` co-optimises K co-equal free voices on the merged attack
grid (the OD-1 destination that replaces the reactive middle layering #0081
shows falling silent). These tests pin the two properties the build rests on:

  * COVERAGE — every co-equal voice sounds across the whole span (the joint
    middle is never the silent afterthought the reactive layer was);
  * the VETOES ARE LOAD-BEARING — the joint solve refuses a forced parallel
    perfect (a fixture it must reject) and never emits one in a free solve.

A joint solver with no fixture it rejects proves nothing, so the rejection
fixture below is the falsifiable core: remove the HC3 veto and it stops failing.
"""
from __future__ import annotations

from fractions import Fraction

from checker.piece_checker import is_parallel_perfect_pair
from episode.episode_solver import (
    EpisodeKnot,
    PairVoiceInput,
    solve_episode_joint,
)
from subject_generator.harmony import (
    MAJOR_SCALE_ST,
    diatonic_pos_to_midi,
    parse_key,
)

_ROOT_PC, _MODE = parse_key(key="C")
_SCALE: tuple[int, ...] = MAJOR_SCALE_ST


def _free_voice(octave: int, opening_degree: int, n: int) -> PairVoiceInput:
    """A free interior-style voice: quarter-note grid of n positions, anchor
    knots at the ends (pl 0), the interior free. `base_pos` is derived from the
    octave + opening degree exactly as the renderer does, so the degrees the
    solver reasons about match the realised register."""
    grid: list[tuple[Fraction, Fraction]] = [
        (Fraction(i, 4), Fraction(1, 4)) for i in range(n)
    ]
    knots: list[EpisodeKnot] = [
        EpisodeKnot(onset=Fraction(0), degree=opening_degree, pitch_level=0),
        EpisodeKnot(onset=Fraction(n - 1, 4), degree=opening_degree, pitch_level=0),
    ]
    return PairVoiceInput(
        rhythm_grid=grid, knots=knots, pl_low=-4, pl_high=5,
        opening_degree=opening_degree, is_above=True,
        base_pos=octave * 7 + (opening_degree - 1),
    )


def _realised(voice: PairVoiceInput, pls: tuple[int, ...]) -> list[int]:
    return [
        diatonic_pos_to_midi(pos=voice.base_pos + pl, root_pc=_ROOT_PC, scale=_SCALE)
        for pl in pls
    ]


class CheckJointSolverCoverage:
    def check_three_voices_all_sound(self) -> None:
        """Every co-equal voice gets a pitch at every grid position — the joint
        middle never drops out (the #0081 coverage property)."""
        voices = [
            _free_voice(octave=2, opening_degree=1, n=8),   # top    base 14
            _free_voice(octave=1, opening_degree=5, n=8),   # middle base 11
            _free_voice(octave=1, opening_degree=1, n=8),   # bottom base 7
        ]
        res = solve_episode_joint(voices=voices, metre=(4, 4), mode="major")
        assert res is not None, "joint-3 solve should be feasible here"
        assert len(res) == 3
        for v, r in zip(voices, res):
            assert len(r.pitch_levels) == len(v.rhythm_grid), (
                "every voice must sound at every grid position"
            )

    def check_output_is_parallel_free(self) -> None:
        """A free joint-3 solve emits no parallel perfect between any voice
        pair at the shared attacks (the HC3 veto holds across all pairs)."""
        voices = [
            _free_voice(octave=2, opening_degree=1, n=8),
            _free_voice(octave=1, opening_degree=5, n=8),
            _free_voice(octave=1, opening_degree=1, n=8),
        ]
        res = solve_episode_joint(voices=voices, metre=(4, 4), mode="major")
        assert res is not None
        midis = [_realised(v, r.pitch_levels) for v, r in zip(voices, res)]
        n = len(midis[0])
        for a in range(3):
            for b in range(a + 1, 3):
                for t in range(1, n):
                    assert not is_parallel_perfect_pair(
                        a1=midis[a][t - 1], b1=midis[b][t - 1],
                        a2=midis[a][t], b2=midis[b][t],
                    ), f"parallel perfect between voices {a},{b} at column {t}"


class CheckJointSolverRejectsForcedParallel:
    def check_pinned_parallel_octave_rejected(self) -> None:
        """The falsifiable fixture: two voices PINNED (every position a knot) to
        move in parallel octaves leave the joint solve no legal vertical, so it
        must return None. Disabling the HC3 parallel veto makes this solve
        succeed — i.e. the test then fails, proving the veto is load-bearing."""
        # Two voices an octave apart (base_pos differ by 7), both pinned to the
        # SAME stepwise degrees so every transition is a parallel octave.
        def pinned(base_pos: int) -> PairVoiceInput:
            degs_pls: list[tuple[int, int]] = [(1, 0), (2, 1), (3, 2)]
            grid = [(Fraction(i, 4), Fraction(1, 4)) for i in range(3)]
            knots = [
                EpisodeKnot(onset=Fraction(i, 4), degree=d, pitch_level=pl)
                for i, (d, pl) in enumerate(degs_pls)
            ]
            return PairVoiceInput(
                rhythm_grid=grid, knots=knots, pl_low=-4, pl_high=5,
                opening_degree=1, is_above=True, base_pos=base_pos,
            )

        res = solve_episode_joint(
            voices=[pinned(14), pinned(7)], metre=(4, 4), mode="major",
        )
        assert res is None, (
            "a fully-pinned parallel-octave pair has no legal joint path; the "
            "solve must reject it (HC3 veto). If this passes, the veto is dead."
        )
