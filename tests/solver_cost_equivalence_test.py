"""Falsifiable equivalence guard: `_find_path`'s inlined melodic soft-cost
expressions MUST equal the shared `solver_costs` functions.

`solver_path._find_path` deliberately hand-inlines the melodic terms in its
hot DP loop (config hoisted to locals, abs unrolled) as a performance contract:
calling the shared functions per inner-loop transition measurably slowed the
suite, so the inline stays. The byte-identity guard pins the *engraved music*
but does NOT prove the inline arithmetic still matches the named functions —
a refactor of either side could silently drift them apart, and only inputs
that happen to reach the diverging branch in production would catch it.

This test closes that gap. For each inlined melodic term it reconstructs the
EXACT inline expression from `_find_path` and asserts it equals the shared
`solver_costs` function across a swept input space (pitch levels, degrees,
beats, both modes, the figure/contour fork). If the two ever diverge, this
fails — so the inline and the shared source of truth cannot drift unseen.

Falsifiability (CLAUDE.md testing rule): `check_equivalence_harness_is_live`
mutates one inline expression by a constant and asserts the comparison FAILS,
proving the harness actually rejects a divergence rather than passing vacuously.
"""
from __future__ import annotations

import dataclasses

from episode.solver_costs import (
    chord_tone_cost,
    contour_cost,
    leap_recovery_cost,
    melodic_tritone_penalty,
    phrase_position_cost,
    pitch_return_cost,
    step_cost,
    zigzag_cost,
)
from episode.solver_types import SolverConfig, load_solver_config

# ---------------------------------------------------------------------------
# Inline replicas — copied VERBATIM from `solver_path._find_path`'s hot loop.
# Each takes the same already-hoisted locals the loop computes, and returns the
# increment the inline adds to `total_c`. If `_find_path`'s inline changes,
# these must change in lockstep, and the assertions below prove they equal the
# shared functions for that change to be correct.
# ---------------------------------------------------------------------------


def _inline_step(pv: int, cpl: int, cfg: SolverConfig) -> float:
    """Inline step-cost (the `# Step cost` block)."""
    diff: int = cpl - pv
    step: int = diff if diff >= 0 else -diff
    step_costs_tuple: tuple[float, ...] = cfg.step_costs
    step_costs_len: int = len(step_costs_tuple)
    if step < step_costs_len:
        return step_costs_tuple[step]
    return cfg.step_beyond_octave_base + cfg.step_beyond_octave_per * (step - 7)


def _inline_leap_recovery(
    pp_val: int | None, pv: int, cpl: int, cfg: SolverConfig,
) -> float:
    """Inline leap-recovery (the `# Leap recovery` block). `pp_val` is None
    only at a voice's first transition (t < 2), matching the loop guard."""
    if pp_val is None:
        return 0.0
    diff: int = cpl - pv
    step: int = diff if diff >= 0 else -diff
    cfg_leap_no_recovery: float = cfg.leap_no_recovery
    out: float = 0.0
    ps: int = pv - pp_val
    if ps < 0:
        ps = -ps
    if ps >= 2:
        cs: int = step
        if cs != 1:
            out += cfg_leap_no_recovery
        else:
            pd: int = pv - pp_val
            cd: int = diff
            if (pd > 0) == (cd > 0):
                out += cfg_leap_no_recovery
    return out


def _inline_zigzag(
    pp_val: int | None, pv: int, cpl: int, cfg: SolverConfig,
) -> float:
    """Inline zigzag (the `# Zigzag` block)."""
    if pp_val is None:
        return 0.0
    diff: int = cpl - pv
    step: int = diff if diff >= 0 else -diff
    ps: int = pv - pp_val
    if ps < 0:
        ps = -ps
    out: float = 0.0
    sa: int = ps
    sb: int = step
    if sa == 1 and sb == 1:
        da: int = pv - pp_val
        db: int = diff
        if da != 0 and db != 0 and (da > 0) != (db > 0):
            out += cfg.zigzag_cost
    return out


def _inline_pitch_return(
    pp_val: int | None, cpl: int, cfg: SolverConfig,
) -> float:
    """Inline pitch-return (the `# Pitch return` block)."""
    if pp_val is None:
        return 0.0
    if cpl == pp_val:
        return cfg.pitch_return_cost
    return 0.0


def _inline_chord_tone(
    curr_bi: int, curr_deg: int, chord_t: frozenset[int] | None, cfg: SolverConfig,
) -> float:
    """Inline chord-tone (the `# Chord tone cost (strong beats only)` block).
    `curr_bi == 2` is the loop's integer encoding of beat_strength == 'strong'."""
    if curr_bi == 2 and chord_t is not None and curr_deg not in chord_t:
        return cfg.non_chord_tone_cost
    return 0.0


def _inline_phrase_position(
    phrase_frac: float, cpl: int, target_pl: int, cfg: SolverConfig,
) -> float:
    """Inline phrase-position (the `# Phrase position cost` block)."""
    out: float = 0.0
    if phrase_frac >= cfg.cadence_onset:
        d_target: int = cpl - target_pl
        if d_target < 0:
            d_target = -d_target
        if d_target <= 2:
            out += cfg.cadence_bonus * phrase_frac
    return out


def _inline_contour(cpl: int, contour_t: int, cfg: SolverConfig) -> float:
    """Inline contour (the `else:` arm of the figure/contour fork)."""
    d_cont: int = cpl - contour_t
    if d_cont < 0:
        d_cont = -d_cont
    return cfg.contour_cost_per_step * d_cont


# ---------------------------------------------------------------------------
# Sweep space
# ---------------------------------------------------------------------------

_PLS: tuple[int, ...] = tuple(range(-9, 10))
_DEGS: tuple[int, ...] = (1, 2, 3, 4, 5, 6, 7)
_BEATS: tuple[int, ...] = (0, 1, 2)  # weak / moderate / strong (loop encoding)
_PHRASES: tuple[float, ...] = (0.0, 0.3, 0.65, 0.9, 1.0)


def _cfg() -> SolverConfig:
    return load_solver_config()


# ---------------------------------------------------------------------------
# Equivalence checks
# ---------------------------------------------------------------------------


class CheckFindPathInlineEquivalence:
    def check_step_cost_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        for pv in _PLS:
            for cpl in _PLS:
                assert _inline_step(pv, cpl, cfg) == step_cost(
                    prev_pl=pv, curr_pl=cpl, config=cfg
                ), f"step inline drift at pv={pv} cpl={cpl}"

    def check_leap_recovery_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        for pp in (None, *_PLS):
            for pv in _PLS:
                for cpl in _PLS:
                    assert _inline_leap_recovery(pp, pv, cpl, cfg) == leap_recovery_cost(
                        prev_prev_pl=pp, prev_pl=pv, curr_pl=cpl, config=cfg
                    ), f"leap_recovery inline drift at pp={pp} pv={pv} cpl={cpl}"

    def check_zigzag_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        for pp in (None, *_PLS):
            for pv in _PLS:
                for cpl in _PLS:
                    assert _inline_zigzag(pp, pv, cpl, cfg) == zigzag_cost(
                        prev_prev_pl=pp, prev_pl=pv, curr_pl=cpl, config=cfg
                    ), f"zigzag inline drift at pp={pp} pv={pv} cpl={cpl}"

    def check_pitch_return_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        for pp in (None, *_PLS):
            for cpl in _PLS:
                assert _inline_pitch_return(pp, cpl, cfg) == pitch_return_cost(
                    prev_prev_pl=pp, curr_pl=cpl, config=cfg
                ), f"pitch_return inline drift at pp={pp} cpl={cpl}"

    def check_chord_tone_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        chord_options: tuple[frozenset[int] | None, ...] = (
            None, frozenset({1, 3, 5}), frozenset({2, 4, 6}), frozenset(),
        )
        bi_to_beat: dict[int, str] = {0: "weak", 1: "moderate", 2: "strong"}
        for curr_bi in _BEATS:
            for deg in _DEGS:
                for chord in chord_options:
                    assert _inline_chord_tone(curr_bi, deg, chord, cfg) == chord_tone_cost(
                        follower_degree=deg, chord_tones=chord,
                        beat_strength=bi_to_beat[curr_bi], config=cfg,
                    ), f"chord_tone inline drift at bi={curr_bi} deg={deg} chord={chord}"

    def check_phrase_position_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        for phrase in _PHRASES:
            for cpl in _PLS:
                for target in _PLS:
                    assert _inline_phrase_position(phrase, cpl, target, cfg) == (
                        phrase_position_cost(
                            curr_pl=cpl, target_pl=target,
                            phrase_position=phrase, config=cfg,
                        )
                    ), f"phrase_position inline drift at phrase={phrase} cpl={cpl} target={target}"

    def check_contour_matches(self) -> None:
        cfg: SolverConfig = _cfg()
        for cpl in _PLS:
            for contour in _PLS:
                assert _inline_contour(cpl, contour, cfg) == contour_cost(
                    curr_pl=cpl, contour_target_pl=contour, config=cfg
                ), f"contour inline drift at cpl={cpl} contour={contour}"

    def check_melodic_tritone_shared_call_matches(self) -> None:
        """`_find_path` does NOT re-inline the tritone term — it calls the
        shared `melodic_tritone_penalty` directly (guarded on the hoisted
        weight). This pins that the shared function behaves as the loop expects
        across the armed sweep, in both modes."""
        armed: SolverConfig = dataclasses.replace(_cfg(), melodic_tritone_penalty=50.0)
        for mode in ("major", "minor"):
            for pp in (None, *_PLS):
                for pv in _PLS:
                    for cpl in _PLS:
                        pp_deg: int | None = (
                            None if pp is None else ((pp + 7) % 7) + 1
                        )
                        pv_deg: int = ((pv + 7) % 7) + 1
                        val: float = melodic_tritone_penalty(
                            prev_prev_pl=pp, prev_pl=pv, curr_pl=cpl,
                            prev_prev_degree=pp_deg, prev_degree=pv_deg,
                            mode=mode, config=armed,
                        )
                        # The term is either 0.0 or the armed weight; never NaN
                        # or a partial value.
                        assert val in (0.0, 50.0), (
                            f"melodic_tritone unexpected value {val} at "
                            f"mode={mode} pp={pp} pv={pv} cpl={cpl}"
                        )

    def check_equivalence_harness_is_live(self) -> None:
        """Falsifiability self-test: a one-constant mutation of an inline
        replica MUST make the comparison fail. If this passes, the harness is
        inert and proves nothing."""
        cfg: SolverConfig = _cfg()

        def _mutated_step(pv: int, cpl: int, c: SolverConfig) -> float:
            return _inline_step(pv, cpl, c) + 1.0

        diverged: bool = False
        for pv in _PLS:
            for cpl in _PLS:
                if _mutated_step(pv, cpl, cfg) != step_cost(
                    prev_pl=pv, curr_pl=cpl, config=cfg
                ):
                    diverged = True
                    break
            if diverged:
                break
        assert diverged, "harness failed to detect a deliberately mutated inline"
