# Duration convention: whole-note units (Fraction(1,4) = crotchet).

"""The close engine (S5.10): append the final cadence AFTER the declared body.

The planner plans the BODY -- `total_bars == body_bars`, the final `CadenceSpec` resolving at
`body_bars` (formal_planner). The close engine then moves that final cadence to resolve at
`body_bars + final.bars`, so the body (bars 1..body_bars) is untouched and the close is a SEPARATE
appended gesture, and extends `total_bars` to `body_bars + final.bars`. Interior cadences live inside
the body and are not moved.

This is the unified close for every genre (docs/Tier3_Design/unified_close.md): the woven sinfonia
lays its whole body and the close is appended after it, and (once the block body stops reserving its
final bars) the same append serves prelude/invention. `body_bars` is never changed, which is what
keeps the post-close invariant (`plan_invariants.assert_declared_total_matches_spans`) able to bite:
the appended range is `total_bars - body_bars` bars long.
"""
from dataclasses import replace
from fractions import Fraction

from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    FormalPlan,
    HarmonicGrid,
    HarmonicSlot,
)
from theory.harmony import parse_key

# The tonic-triad and dominant-triad pitch classes relative to the tonic, for the appended
# close's grid slots. The dominant is major in both modes (the raised leading tone); the tonic
# takes the mode's own third. Whole-bar slots -- annotation granularity, not a spelling grid.
_FIFTH: int = 7
_MAJOR_THIRD: int = 4
_MINOR_THIRD: int = 3
_LEADING_TONE: int = 11
_SUPERTONIC: int = 2
_NATURAL_MINOR_SEVENTH: int = 10


def _close_grid_slots(
    *, key: str, resolution_bar: int, bars: int, bl: Fraction,
) -> list[HarmonicSlot]:
    """The harmonic-grid slots for the appended close: the resolution bar is the tonic, every
    preceding cadence bar the dominant (V .. V | i). One whole-bar slot per bar, in the home key --
    the annotation's honest witness to the appended V - i, so the key and chord bands tile the whole
    piece. Not a spelling grid: the woven surface transports its own certified pitches, and the
    deployment gate exempts the retrieved-cadence span from the grid chord checks."""
    tonic_pc, mode = parse_key(key=key)
    is_minor: bool = mode == "minor"
    slots: list[HarmonicSlot] = []
    for bar in range(resolution_bar - bars + 1, resolution_bar + 1):
        start: Fraction = (bar - 1) * bl
        end: Fraction = bar * bl
        if bar == resolution_bar:
            third: int = (tonic_pc + (_MINOR_THIRD if is_minor else _MAJOR_THIRD)) % 12
            slots.append(HarmonicSlot(
                start=start, end=end, local_key=key, function="T",
                numeral="i" if is_minor else "I", root_pc=tonic_pc,
                chord_pcs=frozenset({tonic_pc, third, (tonic_pc + _FIFTH) % 12}),
                raised_natural_pcs=frozenset(), is_dominant_prep=False))
        else:
            root: int = (tonic_pc + _FIFTH) % 12
            slots.append(HarmonicSlot(
                start=start, end=end, local_key=key, function="D", numeral="V", root_pc=root,
                chord_pcs=frozenset({
                    root, (tonic_pc + _LEADING_TONE) % 12, (tonic_pc + _SUPERTONIC) % 12}),
                # The minor mode raises its natural 7th to the leading tone under the dominant.
                raised_natural_pcs=(
                    frozenset({(tonic_pc + _NATURAL_MINOR_SEVENTH) % 12}) if is_minor
                    else frozenset()),
                is_dominant_prep=False))
    return slots


def append_final_close(plan: FormalPlan) -> FormalPlan:
    """The plan with its final cadence appended after the body and ``total_bars`` extended.

    The final cadence (the last of ``plan.cadences``, resolving at ``body_bars``) is re-placed to
    resolve at ``body_bars + final.bars``; ``total_bars`` becomes that bar. The dramaturgic arc's
    tension curve is padded to the new length with its final value (the close sustains the arrival
    tension) so the scorer's plan curve spans the whole piece."""
    assert plan.cadences, "a plan carries at least its final cadence"
    assert plan.total_bars == plan.body_bars, (
        f"append_final_close runs on a BODY plan (total {plan.total_bars} == body "
        f"{plan.body_bars}); it is the step that makes them differ")
    final: CadenceSpec = plan.cadences[-1]
    assert final.bar == plan.body_bars, (
        f"the final cadence resolves at the body end {plan.body_bars}, not bar {final.bar}")
    appended_bar: int = plan.body_bars + final.bars
    appended_final: CadenceSpec = replace(final, bar=appended_bar)
    arc: DramaturgicArc = replace(
        plan.arc,
        tension_curve=list(plan.arc.tension_curve)
        + [plan.arc.tension_curve[-1]] * final.bars,
    )
    # Extend the harmonic grid over the appended bars so the annotation's key and chord bands tile
    # the whole piece (they read the grid, which otherwise stops at the body end).
    grid: HarmonicGrid = replace(
        plan.harmonic_grid,
        slots=plan.harmonic_grid.slots + tuple(_close_grid_slots(
            key=final.local_key, resolution_bar=appended_bar, bars=final.bars, bl=plan.bar_length)),
    )
    return replace(
        plan,
        cadences=plan.cadences[:-1] + [appended_final],
        total_bars=appended_bar,
        arc=arc,
        harmonic_grid=grid,
    )
