"""The chord-quality invariants a drawn grid must satisfy (S18.4, #0290).

Two rules, both cheap and both falsifiable over a `HarmonicGrid` alone:

  * **Q2** -- no `dominant`-function slot carries a minor-flavoured quality. Measured at
    exactly .000 for `minor7`, `minor` and `major7` over 2,490 dominant chords.
  * **Q3** -- no two adjacent slots share a quality.

They validate the PLAN. That is worth stating plainly, because the plan is currently the
only place the drawn quality survives: finding #0291 records that the broken-chord
renderer re-derives a triad from the scale and never reads `slot.chord_pcs`, so a grid
that passes these checks can still be voiced as plain triads. These checkers are not
weakened by that -- a rule about the grid is true or false about the grid -- but nobody
should read a pass here as evidence about what sounds.

**Only a DRAWN grid is checked.** A grid built without a quality context takes each
degree's one diatonic triad, so consecutive tonic slots legitimately repeat `major` and Q3
would fail on every genre that has not adopted S18. The caller gates on the context's
presence, which is the same gate that decides whether qualities are drawn at all.
"""
from __future__ import annotations

from common.constants_harmonic_grammar import (
    DOMINANT_VETOED_QUALITIES, UNEMITTABLE_QUALITIES,
)
from common.domain import HarmonicGrid, HarmonicSlot
from theory.chord_spelling import identify_quality

# The grid's own function label for the dominant. The mined table speaks the corpus's
# names and the grid speaks T/PD/D; S18's Q2 is stated over the former, so the one place
# the two vocabularies meet is `harmonic_planner_resolve._FUNCTION_NAMES`. Here only the
# grid's spelling is needed, and naming it beats a bare "D" in three comparisons.
_GRID_DOMINANT: str = "D"


def _named(slot: HarmonicSlot) -> str | None:
    """The slot's quality, or None where its chord matches no plain template."""
    return identify_quality(root_pc=slot.root_pc, pcs=slot.chord_pcs)


def check_dominant_quality(*, grid: HarmonicGrid) -> list[str]:
    """Q2: no dominant-function slot takes a minor-flavoured or unemittable quality.

    Returns one message per violation, empty when the grid is clean -- a list rather than
    an assert so a caller can report every violation at once instead of the first.
    """
    vetoed: frozenset[str] = DOMINANT_VETOED_QUALITIES | UNEMITTABLE_QUALITIES
    return [
        f"slot at {slot.start} ({slot.numeral} in {slot.local_key}) has dominant "
        f"function and quality {quality!r}, which the corpus never does: "
        f"{sorted(DOMINANT_VETOED_QUALITIES)} are .000 over 2,490 dominant chords "
        f"and {sorted(UNEMITTABLE_QUALITIES)} is unemittable"
        for slot in grid.slots
        for quality in [_named(slot)]
        if slot.function == _GRID_DOMINANT and quality in vetoed
    ]


def _is_prolongation(before: HarmonicSlot, after: HarmonicSlot) -> bool:
    """True when two adjacent slots are the SAME harmony continuing, not two chords.

    Same root and same pitch classes is one chord held across a slot boundary -- the grid
    splits a cadence bar into PD | D, so an authored dominant routinely spans two slots.
    S18.2 names this case itself: a sustain is "a prolongation or a pedal", which the
    operator ruled out of Q3's scope. A quality cannot be *repeated* by a chord that
    never changed.
    """
    return before.root_pc == after.root_pc and before.chord_pcs == after.chord_pcs


def check_no_repeated_quality(*, grid: HarmonicGrid) -> list[str]:
    """Q3: no two adjacent slots share a quality ACROSS A CHORD CHANGE.

    Two exclusions, both of which are the rule being stated precisely rather than
    loopholes in it:

      * a slot whose chord matches no template -- an unnameable chord has no quality to
        repeat, and treating None as a value would make two cadence chords read as a
        violation;
      * a PROLONGATION (`_is_prolongation`) -- one harmony spanning two slots. Measured:
        prelude seed 1000 holds its authored V across the PD | D split at bars 9, 22 and
        28, and reading those as `major -> major` reports three violations against music
        that contains a single dominant each time.
    """
    return [
        f"slots at {before.start} and {after.start} both carry {quality!r} across a "
        f"chord change ({before.numeral} -> {after.numeral}); Q3 forbids a quality twice "
        f"running (measurements S8.7: runs of 2-4 are suppressed to about half of "
        f"chance, and forbidding a run of two forbids a longer one by construction)"
        for before, after in zip(grid.slots, grid.slots[1:])
        for quality in [_named(before)]
        if quality is not None
        and quality == _named(after)
        and not _is_prolongation(before, after)
    ]


def validate_quality_invariants(*, grid: HarmonicGrid) -> None:
    """Both rules over a DRAWN grid; throws naming every violation at once."""
    violations: list[str] = (
        check_dominant_quality(grid=grid) + check_no_repeated_quality(grid=grid)
    )
    assert not violations, (
        f"{len(violations)} chord-quality invariant violation(s) in the drawn grid:\n  "
        + "\n  ".join(violations))
