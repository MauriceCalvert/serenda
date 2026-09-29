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
    DOMINANT_VETOED_QUALITIES, MIN_SEVENTH_SPAN, UNEMITTABLE_QUALITIES,
)
from common.domain import HarmonicGrid, HarmonicSlot
from theory.chord_spelling import SEVENTH_QUALITIES, identify_quality
from theory.harmony_scale import (
    MAJOR_SCALE_ST, MINOR_HARMONIC_ST, MINOR_MELODIC_ST, MINOR_SCALE_ST, parse_key,
)
from theory.locally_complete import locally_complete_qualities

# The minor scale forms whose union places a diatonic degree, in the same order the LC
# derivation unions them (harmony_scale) -- so a root sitting on the raised 6 or 7 is still
# recognised as its degree rather than read as chromatic.
_SCALE_FORMS: dict[str, tuple[tuple[int, ...], ...]] = {
    "major": (MAJOR_SCALE_ST,),
    "minor": (MINOR_SCALE_ST, MINOR_HARMONIC_ST, MINOR_MELODIC_ST),
}
# `augmented` is locally complete on the harmonic-minor III but the mine never carries it,
# so the draw can never emit it; the drawable palette below drops it to mirror what the
# draw could actually have chosen (quality_layering.md section 4).
_UNDRAWABLE: frozenset[str] = frozenset({"augmented"})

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


def _diatonic_degree(slot: HarmonicSlot) -> int | None:
    """The 1-based diatonic degree of `slot`'s root in its local key, or None if the root
    is chromatic (a secondary dominant on a raised root sits on no diatonic degree).

    Matched against the SAME scale forms the LC palette unions, so a root on the natural or
    raised 6/7 of a minor key resolves to its degree rather than reading as chromatic."""
    key_pc, mode = parse_key(slot.local_key)
    relative: int = (slot.root_pc - key_pc) % 12
    for scale in _SCALE_FORMS[mode]:
        for index, offset in enumerate(scale):
            if offset == relative:
                return index + 1
    return None


def _drawable_palette(slot: HarmonicSlot) -> frozenset[str]:
    """The qualities the draw could have chosen for `slot`: its locally-complete palette,
    less what the draw can never emit (unemittable, undrawable, and -- under dominant
    function -- the Q2-vetoed minor flavours). Empty for a chromatic (non-drawn) root.

    Mirrors `quality_draw.draw_quality`'s vetoes so `_is_lc_cornered` reads what the draw
    could ACTUALLY have chosen: a slot too brief in the note stream to sound a seventh
    (`MIN_SEVENTH_SPAN`) had the seventh-bearing qualities vetoed there, so they are dropped
    here too -- the triad repeat the length gate forces is then exempt from Q3 exactly as an
    LC-forced repeat is, not punished as a free draw collision."""
    degree: int | None = _diatonic_degree(slot)
    if degree is None:
        return frozenset()
    _, mode = parse_key(slot.local_key)
    palette: frozenset[str] = (
        locally_complete_qualities(mode=mode, degree=degree)
        - UNEMITTABLE_QUALITIES - _UNDRAWABLE)
    if slot.function == _GRID_DOMINANT:
        palette -= DOMINANT_VETOED_QUALITIES
    if slot.end - slot.start <= MIN_SEVENTH_SPAN:
        palette -= SEVENTH_QUALITIES
    return palette


def _is_lc_cornered(slots: tuple[HarmonicSlot, ...], index: int) -> bool:
    """True when `slots[index]` had NO non-repeating quality to draw: every quality in its
    drawable locally-complete palette collides with an immediate neighbour.

    This is the LC-forced case the draw yields Q3 on (quality_layering.md Phase A): a
    two-member palette -- most often IV or I, `{major, major7}` -- squeezed between a
    neighbour on each side that takes those very qualities. It is the exact mirror of the
    applied-dominant exemption: a repeat the machinery could not have avoided is not a Q3
    violation. The palette can never exceed two members here, so a slot with any third
    option is never cornered -- the check does not excuse a genuine draw collision."""
    palette: frozenset[str] = _drawable_palette(slots[index])
    if not palette:
        return False
    neighbours: set[str] = set()
    for adjacent in (index - 1, index + 1):
        if 0 <= adjacent < len(slots):
            quality: str | None = _named(slots[adjacent])
            if quality is not None:
                neighbours.add(quality)
    return palette <= neighbours


def _is_lc_forced(slots: tuple[HarmonicSlot, ...], index: int) -> bool:
    """True when the repeat between `slots[index]` and `slots[index + 1]` was forced by the
    locally-complete palette of EITHER slot leaving no alternative."""
    return _is_lc_cornered(slots, index) or _is_lc_cornered(slots, index + 1)


def _is_applied_dominant_pair(before: HarmonicSlot, after: HarmonicSlot) -> bool:
    """True when the shared quality is COMPELLED by the applied-dominant contract, not drawn.

    An applied / secondary dominant carries a slashed numeral ('V/V', 'V/IV'), and it is a
    MAJOR triad by the B2 leading-tone contract (`harmonic_planner_resolve._DOMINANT_BRANCH_QUALITY`)
    that is NEVER drawn. The canonical 'V/V -> V' resolution therefore places two forced majors side
    by side, and the draw machinery could not have chosen otherwise: a DRAWN neighbour of a secondary
    dominant is forbidden 'major' -- the forward veto `_next_authored_quality` when the secondary is
    AFTER, and `previous == 'major'` in `_resolve` when it is BEFORE -- so a both-major adjacency
    touching a secondary dominant is always compelled, never a draw collision. Q3 governs the DRAW,
    so it does not govern this pair. This is the rule stated precisely, the same as `_is_prolongation`,
    not a loophole: without it a 'V/V' before its own 'V' hard-throws a valid applied-dominant
    progression (finding #0296). A '/' cannot appear in a plain diatonic numeral.
    """
    return "/" in before.numeral or "/" in after.numeral


def _is_authored_pair(*, index: int, drawn: frozenset[int]) -> bool:
    """True when NEITHER slot of the pair at *index* drew its quality (`quality_drawn_slots.drawn_slots`): two
    authored majors -- the forced dominant of one key beside the forced dominant of the next across a key seam, V of
    A minor then V of D -- that no draw chose, so the draw's no-repeat preference has nothing to govern
    (toccata_prelude A/38, G/54). The applied-dominant pair is the case whose numerals show it."""
    return index not in drawn and index + 1 not in drawn


def check_no_repeated_quality(*, grid: HarmonicGrid, drawn: frozenset[int]) -> list[str]:
    """Q3: no two adjacent slots share a quality ACROSS A CHORD CHANGE.

    *drawn* is the set of slot indices whose quality the S18 draw chose (`quality_drawn_slots.drawn_slots`).
    Five exclusions, all of which are the rule being stated precisely rather than
    loopholes in it:

      * a slot whose chord matches no template -- an unnameable chord has no quality to
        repeat, and treating None as a value would make two cadence chords read as a
        violation;
      * a PROLONGATION (`_is_prolongation`) -- one harmony spanning two slots. Measured:
        prelude seed 1000 holds its authored V across the PD | D split at bars 9, 22 and
        28, and reading those as `major -> major` reports three violations against music
        that contains a single dominant each time.
      * an APPLIED-DOMINANT pair (`_is_applied_dominant_pair`) -- 'V/V -> V' and its kin, whose
        two majors are forced by the B2 leading-tone contract, not drawn (finding #0296).
      * an LC-FORCED repeat (`_is_lc_forced`) -- a slot whose locally-complete palette leaves
        no non-repeating quality, so Q3 yields rather than dead-ends (quality_layering.md
        Phase A). The mirror of the applied-dominant case: a repeat the draw could not avoid.
      * an AUTHORED pair (`_is_authored_pair`) -- neither slot drew, so no draw collided.
    """
    slots: tuple[HarmonicSlot, ...] = grid.slots
    return [
        f"slots at {slots[i].start} and {slots[i + 1].start} both carry {quality!r} across "
        f"a chord change ({slots[i].numeral} -> {slots[i + 1].numeral}); Q3 forbids a "
        f"quality twice running (measurements S8.7: runs of 2-4 are suppressed to about "
        f"half of chance, and forbidding a run of two forbids a longer one by construction)"
        for i in range(len(slots) - 1)
        for quality in [_named(slots[i])]
        if quality is not None
        and quality == _named(slots[i + 1])
        and not _is_prolongation(slots[i], slots[i + 1])
        and not _is_applied_dominant_pair(slots[i], slots[i + 1])
        and not _is_lc_forced(slots, i)
        and not _is_authored_pair(index=i, drawn=drawn)
    ]


def validate_quality_invariants(*, grid: HarmonicGrid, drawn: frozenset[int]) -> None:
    """Both rules over a DRAWN grid (*drawn*: the slots that drew, Q3's scope); throws naming every violation."""
    violations: list[str] = (
        check_dominant_quality(grid=grid) + check_no_repeated_quality(grid=grid, drawn=drawn)
    )
    assert not violations, (
        f"{len(violations)} chord-quality invariant violation(s) in the drawn grid:\n  "
        + "\n  ".join(violations))
