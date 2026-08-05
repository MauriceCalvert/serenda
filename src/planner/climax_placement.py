"""WHERE the piece's textural climax sits -- the mined placement law of the invention slice.

The inventions state their intensity peak as a TEXTURE event inside the unbroken span, never as
a cadence, and the dossier is explicit that the placement, not the device, is the reusable part:
*"PLACE the intensity peak at or just after the tonal far point using one of three interchangeable
devices -- a stretto pile-up of entries, a diminution wave (currency halves), or a raw density
surge"*, and *"the devices themselves are generic; the placement contract is the reusable law"*
(data/mined/inventions/form_dossier.md, textural-climax panel, grounded in 9 b25-32, 18 b13-16,
13 b29-32, 1357 b21-24, 1358 b9-11, 1362 b13-16, 16 b13-16, 1353 b29-32).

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

# The climax panel's mined length. Every grounded instance runs 3-8 bars and 4 is the clear mode
# (18 b13-16, 13 b29-32, 1357 b21-24, 1362 b13-16, 16 b13-16, 1353 b29-32; 9 b25-32 is the long
# outlier and 1358 b9-11 the short one). A device block longer than this is not a climax PANEL --
# it is the piece's ground, and halving its currency for nineteen bars would state a new prevailing
# speed rather than a wave. Such a block is declined and the piece keeps its uniform currency,
# which is what 7 of the 15 do.
CLIMAX_MAX_BARS: int = 6

_SEMITONES_PER_FIFTH: int = 7
_PITCH_CLASSES: int = 12


def fifths_distance(*, key: str, home: str) -> int:
    """How far *key* sits from *home* on the circle of fifths, 0..6 (the shorter way round).

    The tonal distance the dossier's "far point" is measured in: a dominant is 1, a relative or
    subdominant-side minor 1-3, the flat-side far point 4-6. Mode is deliberately NOT part of the
    measure -- the slice's far points are a MINOR-REGION chain whose relative major sits at the
    same remove, and counting the mode as extra distance would rank the relative minor above the
    genuine flat-side arrival."""
    steps: int = (tonic_midi_class(key) - tonic_midi_class(home)) % _PITCH_CLASSES
    for k in range(_PITCH_CLASSES):
        if (k * _SEMITONES_PER_FIFTH) % _PITCH_CLASSES == steps:
            return min(k, _PITCH_CLASSES - k)
    raise AssertionError(f"no circle-of-fifths position for {key!r} against home {home!r}")


def climax_block(
    *, blocks: list[tuple[int, int, str]], key_journey: list[tuple[int, str]], home: str,
    max_bars: int = CLIMAX_MAX_BARS,
) -> "int | None":
    """The index into *blocks* of the climax panel -- the block sounding the tonal FAR POINT --
    or None when no block qualifies.

    Ties go to the LATEST qualifying block, because the law places the peak *at or just after* the
    far point: when a key is held across several blocks the climax belongs to the last of them, not
    the arrival. A block longer than *max_bars* is declined (see CLIMAX_MAX_BARS) rather than
    trimmed -- trimming would split a walked device span, and the device chain must stay
    recoverable from the notes (the round-trip gate).

    None is a real answer, not a failure: a piece whose far point falls inside its ground device
    keeps one uniform currency throughout, exactly as the majority of the slice does."""
    assert blocks, "climax_block: the tiling has no blocks"
    best: "int | None" = None
    best_distance: int = 0
    for i, (start, bars, _dev) in enumerate(blocks):
        if bars > max_bars:
            continue
        distance: int = fifths_distance(
            key=key_at_bar(key_journey=key_journey, bar=start), home=home)
        if distance >= best_distance and distance > 0:
            best, best_distance = i, distance
    return best
