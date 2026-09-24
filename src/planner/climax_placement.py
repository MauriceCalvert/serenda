"""WHERE the piece's textural climax and its terminal liquidation sit -- the mined placement laws
of the invention slice's arc.

The inventions state their intensity peak as a TEXTURE event inside the unbroken span, never as
a cadence, and the dossier is explicit that the placement, not the device, is the reusable part:
*"PLACE the intensity peak at or just after the tonal far point using one of three interchangeable
devices -- a stretto pile-up of entries, a diminution wave (currency halves), or a raw density
surge"*, and *"the devices themselves are generic; the placement contract is the reusable law"*
(the 2026-08-04 inventions form dossier, textural-climax panel, grounded in 9 b25-32, 18 b13-16,
13 b29-32, 1357 b21-24, 1358 b9-11, 1362 b13-16, 16 b13-16, 1353 b29-32).

That dossier is NO LONGER IN THE TREE: #0277 bounded the analysis result and removed the prose
and profiles from `data/mined/<slice>/`, so the quotations and bar ranges in this module are the
surviving record of the measurements the placement law rests on, not a pointer to a live file.
They are reproduced here verbatim rather than cited, so re-deriving the law does not require the
deleted artefact -- and so a future re-mine can be checked against what this one actually said.

This module answers only the WHERE. It names the walked device block that carries the far point;
the caller decides what to do there. Pure and deterministic (A005): a function of the key journey
and the block tiling, no RNG.

Diminution is the one climax device of the three that this engine can currently state, and the
only cell transform the slice's dossier grounds -- melodic INVERSION and retrograde appear nowhere
in it (its "inversion" is always hand-role inversion or invertible counterpoint, both of which are
D.trade), so binding those as develop modes would author a recipe the corpus does not carry.
"""
from __future__ import annotations

from planner.key_planner import key_at_bar, tonic_midi_class
from theory.fifths import fifths_distance_pc

# The climax panel's mined length. Every grounded instance runs 3-8 bars and 4 is the clear mode
# (18 b13-16, 13 b29-32, 1357 b21-24, 1362 b13-16, 16 b13-16, 1353 b29-32; 9 b25-32 is the long
# outlier and 1358 b9-11 the short one). A device block longer than this is not a climax PANEL --
# it is the piece's ground, and halving its currency for nineteen bars would state a new prevailing
# speed rather than a wave. Such a block is declined and the piece keeps its uniform currency,
# which is what 7 of the 15 do.
CLIMAX_MAX_BARS: int = 6

# The mined mode of the climax panel is 4 bars (see CLIMAX_MAX_BARS's grounding). A 1-2 bar
# far-point `D.modulate` arrival -- what the shipped preludes walk tiles there -- is too short to
# state a climax as anything but a transient (#0207 phase 2: every far-point tension carrier
# measured inert on a 1-2 bar panel). `widen_climax_panel` grows the arrival to this SUSTAINED
# length so the diminution wave, the descending-fifths sequence and the prepared suspension chain
# have a held span to crest into. 4 is the mode and the top of the mined `D.modulate` span (2..4),
# so a widened panel is a longer modulate, not a new device length.
CLIMAX_PANEL_BARS: int = 4

# The climax must END by this fraction of the span. The mined instances put its end at 0.750
# (1357 b24/32) at the very latest, then 0.727 (1362), 0.696 (16), 0.615 (13), 0.516 (1353),
# 0.478 (1358), 0.471 (18) -- and the dossier states the bound in words as well: "maximum
# imitative compression at the tonal far point, not at the exposition or the close". Past this
# the piece is in its retransition and then its LIQUIDATION, whose earliest measured start is
# 0.778 and whose median is ~0.91. A climax placed in that zone is not a climax at all -- it
# arrives as a cadenza a bar before the close, which is what the ear reported on 2026-08-05.
CLIMAX_LATEST_END: float = 0.75

# The terminal liquidation is UNIVERSAL in the slice (15/15) and runs "the final 1-3 bars"; the
# last walked block before the cadence is 2-4 bars in the corpus census of what precedes D.close
# (D.sequence.up 5, D.sequence.down 4, D.imitate 3, D.modulate 3 of the fifteen). A longer block
# is the piece's GROUND, not a liquidation panel: collapsing nineteen bars would restate the
# prevailing density rather than close with it, so it is declined and the piece ends as before.
LIQUIDATION_MAX_BARS: int = 4


def fifths_distance(*, key: str, home: str) -> int:
    """How far *key* sits from *home* on the circle of fifths, 0..6 (the shorter way round).

    The tonal distance the dossier's "far point" is measured in: a dominant is 1, a relative or
    subdominant-side minor 1-3, the flat-side far point 4-6. Mode is deliberately NOT part of the
    measure -- the slice's far points are a MINOR-REGION chain whose relative major sits at the
    same remove, and counting the mode as extra distance would rank the relative minor above the
    genuine flat-side arrival.

    The arithmetic itself is `theory.fifths.fifths_distance_pc` -- the analysis layer needs the
    same measure and may not import the planner, so this is the key-name spelling of it."""
    return fifths_distance_pc(pc=tonic_midi_class(key), home_pc=tonic_midi_class(home))


def liquidation_block(
    *, blocks: list[tuple[int, int, str]], max_bars: int = LIQUIDATION_MAX_BARS,
) -> "int | None":
    """The index of the block that LIQUIDATES into the cadence -- the last walked block -- or None
    when it is too long to be a closing panel.

    The slice's one universal contract (15/15): *"CLOSE with a written-out ritard of 1-3 bars:
    density collapses 2-5x to the piece minimum, register drops to the piece floor"*. The
    deceleration the ear asks for at the close is a DENSITY ritard, not a slower prevailing note
    value -- the dossier is emphatic that currency does not slow here, and that the mined signature
    is *"the faster-but-THINNER pairing at the close ... a contract our terminal bars should honour
    rather than the intuitive fast-and-dense"*. Augmenting the cell delivers exactly the thinner
    half: the same figure at twice the note length, so half as many notes fill the bar.

    No position test is needed -- the cadence bars are reserved out of the tiling upstream, so the
    last block IS the bar or bars immediately before the close."""
    assert blocks, "liquidation_block: the tiling has no blocks"
    return len(blocks) - 1 if blocks[-1][1] <= max_bars else None


def climax_block(
    *, blocks: list[tuple[int, int, str]], key_journey: list[tuple[int, str]], home: str,
    total_bars: int, max_bars: int = CLIMAX_MAX_BARS,
    latest_end: float = CLIMAX_LATEST_END,
) -> "int | None":
    """The index into *blocks* of the climax panel -- the block sounding the tonal FAR POINT --
    or None when no block qualifies.

    Ties go to the LATEST qualifying block, because the law places the peak *at or just after* the
    far point: when a key is held across several blocks the climax belongs to the last of them, not
    the arrival. A block longer than *max_bars* is declined (see CLIMAX_MAX_BARS) rather than
    trimmed -- trimming would split a walked device span, and the device chain must stay
    recoverable from the notes (the round-trip gate). A block ENDING past *latest_end* of the span
    is declined too (see CLIMAX_LATEST_END): that zone belongs to the retransition and the
    liquidation, and a climax there lands as a cadenza rather than a peak.

    None is a real answer, not a failure: a piece whose far point falls inside its ground device,
    or only after the closing region has begun, keeps one uniform currency throughout -- exactly as
    the majority of the slice does."""
    assert blocks, "climax_block: the tiling has no blocks"
    assert total_bars > 0, f"climax_block: total_bars must be positive, got {total_bars}"
    best: "int | None" = None
    best_distance: int = 0
    for i, (start, bars, _dev) in enumerate(blocks):
        if bars > max_bars:
            continue
        if (start + bars - 1) / total_bars > latest_end:
            continue
        distance: int = fifths_distance(
            key=key_at_bar(key_journey=key_journey, bar=start), home=home)
        if distance >= best_distance and distance > 0:
            best, best_distance = i, distance
    return best


# A donor block the climax may NOT absorb, because absorbing it would move something the widen is
# not allowed to move. A `D.modulate` carries a KEY STEP (its start bar is where the journey steps
# a fifth), so eating one would silently re-key the panel. A `D.solo` was excluded because the solo
# bars were once re-derived off the ORIGINAL tiling, which a widened panel would contradict; since
# S1.0 C21 the owner schedule states them off the widened blocks, so the exclusion is kept as the
# ear-approved behaviour, and lifting it would move notes -- a musical question, not a correctness one.
_UNABSORBABLE: frozenset[str] = frozenset({"D.modulate", "D.solo"})


def widen_climax_panel(
    *, blocks: list[tuple[int, int, str]], climax: "int | None",
    liquidation: "int | None", key_journey: list[tuple[int, str]],
    target_bars: int = CLIMAX_PANEL_BARS,
) -> list[tuple[int, int, str]]:
    """Grow the climax block FORWARD into its follower to a sustained *target_bars* panel, returning
    the re-tiled blocks (the input is not mutated). A no-op that returns *blocks* unchanged when
    there is no climax, it is already long enough, or its follower cannot donate.

    The climax START is held fixed, so no `D.modulate` start moves and the key journey -- derived
    from the modulate positions upstream (`device_schedule_geometry.key_journey`) -- is byte-
    identical. Only the boundary between the climax and its immediate follower moves later; the
    follower shrinks from its front and every later block is untouched, so the body stays contiguous
    and the total bar count is unchanged. The block INDICES are stable (no block is added or removed),
    which is why the caller's `climax`/`liquidation` indices remain valid after the call.

    The follower is REFUSED as a donor when it is a key step or a solo (`_UNABSORBABLE`), the
    terminal liquidation panel, or it lies past a KEY-JOURNEY SEAM: a block carries ONE `from_key`
    (its start bar's key), but the grid keys each bar for itself, so absorbing a follower bar in a
    DIFFERENT key would leave the widened panel spelling, in its own frame, a chord tone diatonic
    only in that other key -- `spun_cell.chord_snap_offsets` then throws (a Dm far-point panel that
    ate a `V of G` bar cannot reach its F#). `_UNABSORBABLE` catches the explicit key-step device
    (`D.modulate`); the spine also changes key at ordinary block seams under any device, so the take
    is bounded at the first such seam here. It must keep at least one bar of its own -- a donor eaten
    whole would delete a block and shift every index. When the follower can donate only part of what
    the panel wants, the panel takes what it can: a shorter sustained panel still states the far point
    better than a 1-bar arrival, and the crest degrades gracefully (a far point at the END of its key
    region cannot widen forward at all, and stays the 1-bar arrival it was)."""
    if climax is None:
        return blocks
    start, bars, dev = blocks[climax]
    if bars >= target_bars:
        return blocks
    follower: int = climax + 1
    if follower >= len(blocks) or follower == liquidation:
        return blocks
    f_start, f_bars, f_dev = blocks[follower]
    if f_dev in _UNABSORBABLE:
        return blocks
    climax_key: str = key_at_bar(key_journey=key_journey, bar=start)
    # The first bar after the panel whose planned key differs from the panel's -- the seam the take
    # must not cross. `default` when the follower stays in-key: no bound beyond the donor's own bars.
    next_seam: int = min(
        (b for b, k in key_journey if b > start and k != climax_key),
        default=start + bars + f_bars,
    )
    take: int = min(target_bars - bars, f_bars - 1, next_seam - (start + bars))
    if take <= 0:
        return blocks
    out: list[tuple[int, int, str]] = list(blocks)
    out[climax] = (start, bars + take, dev)
    out[follower] = (f_start + take, f_bars - take, f_dev)
    return out
