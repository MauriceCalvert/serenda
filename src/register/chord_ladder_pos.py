"""The chord-tone ladder in diatonic-POSITION space, derived from the slot's chord (D4).

The one shared ladder (A007). `theory/chord_ladder.py` is its MIDI-space sibling and is
untouched: that one filters the companion's candidates, this one makes the figure's notes,
and #0294 exists because the two were confused for each other.

**The rule (D4, operator-ruled).** The rungs are the slot's chord tones **above the root**,
ascending, tiled by the octave from `base_pos`. The root is EXCLUDED because the bass states
it -- measured at 83.3% of spans, against 1.7% before the bass-root fix. Derived from
`slot.chord_pcs` on every call; never a fixed tuple, which is what
`FIGURATION_CHORD_TONE_LADDER` and `_TRIAD_POS_OFFSETS` both were.

**The PEDAL exception (`include_root`).** D4's 83.3% is a WALKING bass restating the root. Over a
HELD pedal the bass sounds the root once and sustains, so the upper figure states the root itself
(99% of corpus pedal regions; interval 0 the single most-played tone at 21%, authored from a WTC/organ pedal-region corpus scan; source dossier retired in the canonical.db rebuild, #0269).
A pedal figure therefore calls the ladder with `include_root=True`, which prepends the root as
rung 0 -- but only where that keeps the run a chord-tone LEAP run (a triad wraps 0,2,4 -> 7, a
third; a seventh would wrap 6 -> 7, a second, so it keeps its root-excluded 3rd/5th/7th). An explicitly fixed
off-root pedal therefore uses the planned diatonic triad in its arpeggio slots. Only
`realize_broken_chord` (the pedal runner, reached solely for `pedal`-family spans) passes it.

**Why the root's exclusion is what makes the ladder safe, not merely idiomatic.** A monotonic
run must keep every adjacent rung a third or wider or it stops re-detecting as `F.arpeggio`,
and the mine's keep-gates are stated over that predicate. Excluding the root guarantees it
for every chord shape, including the two Bach actually drops (`planner_authority_measurements`
S8.10: fifth absent 20.8%, third 13.8%):

    chord                     offsets    adjacent gaps    wrap gap
    triad                     2, 4       2                4 -> 9  = 5
    seventh                   2, 4, 6    2, 2             6 -> 9  = 3
    seventh, fifth dropped    2, 6       4                6 -> 9  = 3
    seventh, third dropped    4, 6       2                6 -> 11 = 5

Every gap is >= 2 diatonic steps, and a diatonic third is >= 3 semitones
(`PIECE_LEAP_MIN_SEMITONES`). The retained-root ladder could not do this: root/3rd/7th tiles
to a SECOND at the octave seam (0, 2, 6 -> 7), which is why #0294's S4.2 had to choose
between skipping the seam rung and dropping the root. D4 drops the root.

**Intervals, not scale degrees.** The offsets come from the interval ABOVE THE ROOT, never
from looking each pitch class up in the frame key's scale. A secondary dominant or a borrowed
chord carries pitch classes outside the frame key's diatonic set, and a scale lookup would
either throw or silently pick the wrong degree; a major and a minor third are both "the
third" and both map to 2. This is the one place the ladder meets chromaticism, and it
degrades correctly.

**The ladder is TERTIAN-ONLY, and that is the gap invariant's meaning rather than a choice.**
A chord carrying an added ninth (offsets 1, 2, 4) or a suspended fourth (3, 4) puts two rungs
a SECOND apart, so `assert_gaps` refuses it. It cannot do otherwise: "every adjacent rung a
third or wider" and "this chord contains two adjacent scale degrees" are contradictory. The
ladder therefore REFUSES such a slot loudly rather than emitting a run that would silently
fail the `F.arpeggio` predicate downstream. If a slot legitimately carries a ninth or a
suspension, the answer is a different primitive, not a quieter ladder.

**What this does NOT fix**, stated so the gate is not read as covering it: the ladder chooses
which chord DEGREE sounds, and `RealizeRoles.pos_midi` then maps that position through a pure
diatonic map of the frame key, applying no accidental. On a chord that is not the diatonic
triad on its root the emitted PITCH is still the diatonic one. That is #0294's remaining half
and its detector is `realize_contract.py:45`.
"""
from __future__ import annotations

from common.domain import HarmonicSlot

_DEGREES_PER_OCTAVE: int = 7

# Interval above the root, in semitones -> its diatonic-position offset. Tertian, because a
# baroque chord is a stack of thirds: a third is 3 or 4 semitones, a fifth is diminished,
# perfect or augmented (6/7/8), a seventh is diminished, minor or major (9/10/11). The rarer
# added tones (the second/ninth, the suspended fourth) map to their own degree.
_OFFSET_BY_INTERVAL: dict[int, int] = {
    1: 1, 2: 1,          # second / ninth
    3: 2, 4: 2,          # minor or major third
    5: 3,                # perfect fourth (a suspension, not a tertian tone)
    6: 4, 7: 4, 8: 4,    # diminished, perfect, augmented fifth
    9: 6, 10: 6, 11: 6,  # diminished, minor, major seventh
}

# A diatonic third: the floor every adjacent gap must clear, in diatonic steps. Two positions
# apart IS a third (root->3rd is 0->2), so this is 2, and it is what makes the run a LEAP run.
_MIN_GAP_STEPS: int = 2


def _ladder_rungs(slot: HarmonicSlot, include_root: bool = False) -> tuple[tuple[int, int], ...]:
    """(diatonic-position offset, ACTUAL pitch class) per chord tone above the root, ascending.

    The offset is the tertian POSITION (which degree sounds); the pc is the chord's REAL tone, so a
    caller can spell an altered chord tone -- a raised leading tone, a borrowed third -- at its true
    pitch instead of the frame key's diatonic approximation (#0294). Root excluded (D4). Raises on a
    chord tone this ladder cannot place, rather than guessing a degree. Deterministic: intervals are
    read in sorted order, so a rare two-tones-one-offset chord resolves the same way every call.

    **`include_root` (the PEDAL exception to D4).** D4 excludes the root because a WALKING bass
    states it (83.3% of spans). Over a HELD pedal the bass sounds the root ONCE and sustains, and the
    corpus upper voice states the root in 99% of pedal regions -- interval 0 is the single most-played
    tone (21%, authored from a WTC/organ pedal-region corpus scan; source dossier retired in the canonical.db rebuild, #0269). So a pedal figure PREPENDS the root, but only where doing so keeps
    the run a chord-tone LEAP run (`_gaps_ok`): a triad stays all-leaps with the root (0,2,4 wraps to
    7), a seventh does not (0,2,4,6 wraps 6->7, a second) and keeps its root-excluded 3rd/5th/7th
    (already a 3-rung, non-thin ladder). Non-pedal callers default to `include_root=False` -- the D4
    walking-bass rule -- and are byte-unchanged.
    """
    root: int = slot.root_pc
    by_offset: dict[int, int] = {}
    for interval in sorted((pc - root) % 12 for pc in slot.chord_pcs):
        if interval == 0:
            continue                      # the root: the bass states it (D4)
        assert interval in _OFFSET_BY_INTERVAL, (
            f"chord tone {interval} semitones above the root of {slot.numeral!r} "
            f"(pcs {sorted(slot.chord_pcs)}, root {slot.root_pc}) has no diatonic-position "
            f"offset -- extend register.chord_ladder_pos._OFFSET_BY_INTERVAL, and say what "
            f"degree the tone IS rather than rounding it to a neighbour"
        )
        by_offset[_OFFSET_BY_INTERVAL[interval]] = (root + interval) % 12
    rungs = tuple(sorted(by_offset.items()))
    assert rungs, (
        f"slot {slot.numeral!r} (pcs {sorted(slot.chord_pcs)}, root {slot.root_pc}) has no "
        f"chord tone above its root -- a ladder of the root alone cannot make a figure"
    )
    if include_root and _gaps_ok((0,) + tuple(off for off, _ in rungs)):
        rungs = ((0, root),) + rungs      # the held pedal's root, where it stays a leap run
    assert_gaps(tuple(off for off, _ in rungs))
    return rungs


def ladder_offsets(slot: HarmonicSlot, include_root: bool = False) -> tuple[int, ...]:
    """The slot's chord tones above the root, as ascending diatonic-position offsets (D4). With
    `include_root` the held-pedal root is prepended where it stays a leap run (see `_ladder_rungs`)."""
    return tuple(off for off, _ in _ladder_rungs(slot, include_root))


def _gaps_ok(offsets: tuple[int, ...]) -> bool:
    """True iff every adjacent rung and the octave wrap are >= a diatonic third apart -- the
    F.arpeggio leap invariant as a pure PREDICATE (`assert_gaps` is its asserting form). Used to
    test whether the pedal root may be prepended (`_ladder_rungs` include_root)."""
    if not offsets:
        return False
    wrapped = offsets + (offsets[0] + _DEGREES_PER_OCTAVE,)
    return all(hi - lo >= _MIN_GAP_STEPS for lo, hi in zip(wrapped, wrapped[1:]))


def assert_gaps(offsets: tuple[int, ...]) -> None:
    """Every adjacent rung, and the octave wrap, at least a diatonic third apart.

    The invariant the whole ladder exists to keep: a monotonic run over these rungs is a
    chord-tone LEAP run, so it re-detects as `F.arpeggio` and the mine's keep-gates still
    mean what they say. Including the root breaks it at the wrap (6 -> 7 is a second), which
    is the reject fixture -- EXCEPT on a triad, where the root wraps to a third (0,2,4 -> 7);
    that is the gap `_ladder_rungs(include_root=...)` tests before prepending the pedal root.
    """
    assert offsets, "assert_gaps: no rungs"
    wrapped = offsets + (offsets[0] + _DEGREES_PER_OCTAVE,)
    for lo, hi in zip(wrapped, wrapped[1:]):
        assert hi - lo >= _MIN_GAP_STEPS, (
            f"ladder rungs {offsets} put {lo} and {hi} {hi - lo} diatonic step(s) apart -- a "
            f"monotonic run over them is no longer a chord-tone leap run (F.arpeggio). The "
            f"root (offset 0) is the usual cause: it tiles to a SECOND at the octave seam, "
            f"which is why D4 excludes it."
        )


def chord_tone_pos(*, base_pos: int, rung: int, slot: HarmonicSlot,
                   include_root: bool = False) -> int:
    """The `rung`-th chord tone above (rung >= 0) or below (rung < 0) `base_pos`.

    Ascending monotonically through the slot's tones above its root, then the next octave's.
    `rung` may be negative: a descending run reaches below the base, and Python's floor
    division makes the tiling continue correctly downward. `include_root` prepends the held-pedal
    root as rung 0 where it stays a leap run (see `_ladder_rungs`)."""
    rungs = _ladder_rungs(slot, include_root)
    n = len(rungs)
    return base_pos + rungs[rung % n][0] + _DEGREES_PER_OCTAVE * (rung // n)


def chord_tone_pos_and_pc(*, base_pos: int, rung: int, slot: HarmonicSlot,
                          include_root: bool = False) -> tuple[int, int]:
    """The `rung`-th chord tone's (diatonic position, ACTUAL pitch class).

    The position is `chord_tone_pos`'s; the pc is the chord's real tone, so an emitter can SPELL
    an altered chord tone at its true pitch rather than the frame key's diatonic one (#0294).
    `include_root` prepends the held-pedal root (see `_ladder_rungs`)."""
    rungs = _ladder_rungs(slot, include_root)
    n = len(rungs)
    off, pc = rungs[rung % n]
    return base_pos + off + _DEGREES_PER_OCTAVE * (rung // n), pc


def rungs_per_octave(slot: HarmonicSlot, include_root: bool = False) -> int:
    """How many rungs this chord's ladder has before it tiles to the next octave.

    The ladder's UNIT, and D4 made it vary: a triad has 2 rungs above the root, a seventh 3.
    Any caller expressing a run's extent in rungs must convert through this, or a constant
    tuned for one chord shape silently means a different musical distance on another -- which
    is exactly how `_ARPEGGIO_SPAN_RUNGS = 6` came to overshoot the compass by an octave on
    triads at T6. `include_root` counts the prepended pedal root (a triad becomes 3 rungs)."""
    return len(ladder_offsets(slot, include_root))
