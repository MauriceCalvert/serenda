# Degree convention: 1-based (tonic=1, leading tone=7)

"""How the passage engine CONDITIONS the harmonic walk on its frame (`docs/Tier3_Design/violin_prelude.md`
S11.4, S11.6): `admits`, `guarded` and `plain`, the three things `solo_line_walk_rules.bar_rules` and
`solo_line_quality.applied_dominants` take from a line engine.

`admits` narrows a bar to the roots the passage's SURFACE can stand on there, read as the grid will realise
each chord (`realised_triad`: the natural triad, but a minor key's V is the true dominant --
`theory.grid_harmony`, never restated here):

  * a section's first bar keeps to its `anchor` degree (the departure's V of X, a pin passage's I);
  * a PIN bar admits a root only if (1) its chord holds the walker's note and (2) it leaves the other rank
    O a pitch -- a member on the far side of the pin from the walker, never the pin's or the walker's
    pitch, inside the compass and under the apex (`other_pitches`);
  * a FALL bar admits a root only if its chord has a complete voicing -- its three members, one each,
    above the bass and under the apex (`voiced`, over `voicings`, the one definition the surface's re-fit
    chooses among); where the bass is free, above some member in the compass.

(2) and the complete voicing are the free ranks having a pitch (`ranks_hold`): the plan census holds every
walk to them bar by bar, and admitting on them is what makes that true by construction. `guarded` is every
fall bar but each passage's first (two identical fall bars can only come from a hold, and the guard refuses
a second consecutive one); `plain` is every bar outside the sections the frame lets carry an applied
dominant.
"""
from __future__ import annotations

from collections.abc import Iterable
from itertools import combinations

from common.domain_frame import FIGURES, SIDES, Passage
from common.domain_model_parts import PITCH_CLASSES
from composition_model.solo_line_walk_anchors import NUMERALS, natural_scale
from theory.grid_harmony import dominant_triad_pcs, triad_pcs
from theory.harmony_scale import parse_key

FAR = "far"                  # `passages.yaml` other: the one rule `other_pitches` implements
COMPLETE = "complete"        # `passages.yaml` fall: the one rule `voiced` implements
_FALL, _PIN = FIGURES
_BELOW = SIDES[0]
DOMINANT_INDEX = NUMERALS.index("V")    # the dominant's index on a natural scale; the one definition
_MINOR = "minor"


def realised_triad(*, key: str, root: int) -> frozenset[int]:
    """The pitch classes `root`'s chord sounds in `key`, as the grid realises it."""
    at = natural_scale(parse_key(key)).index(root)
    if parse_key(key)[1] == _MINOR and at == DOMINANT_INDEX:
        return dominant_triad_pcs(key)
    return triad_pcs(key, at + 1)


def other_pitches(*, members: frozenset[int], passage: Passage, bar: int, floor: int,
                  apex: int) -> tuple[int, ...]:
    """O's admissible pitches at `bar` of a pin passage under a chord of these pitch classes -- the realised
    triad where the walk admits a root, the grid slot's own chord where the surface re-fits O."""
    pin, walker = passage.pin, passage.walker[bar - passage.first_bar]
    low, high = (pin + 1, apex - 1) if passage.side == _BELOW else (floor, pin - 1)
    return tuple(p for p in range(low, high + 1)
                 if p % PITCH_CLASSES in members and p not in (pin, walker))  # lawcheck: L028 pitch-class fold


def voicings(*, members: frozenset[int], bass: int, apex: int) -> tuple[tuple[int, ...], ...]:
    """Every COMPLETE voicing of a chord of these pitch classes over `bass`: its members, one each, rising,
    above the bass and under the apex -- lowest first, so the first is the close voicing."""
    pool = [p for p in range(bass + 1, apex) if p % PITCH_CLASSES in members]  # lawcheck: L028 pitch-class fold
    return tuple(v for v in combinations(pool, len(members))
                 if {p % PITCH_CLASSES for p in v} == members)  # lawcheck: L028 pitch-class fold


def voiced(*, key: str, root: int, bass: int | None, floor: int, apex: int) -> bool:
    """Whether `root`'s chord has a complete voicing above `bass` (any member in the compass when free)."""
    members = realised_triad(key=key, root=root)
    basses = [bass] if bass is not None else [
        p for p in range(floor, apex) if p % PITCH_CLASSES in members]  # lawcheck: L028 pitch-class fold
    return any(voicings(members=members, bass=low, apex=apex) for low in basses)


def ranks_hold(*, key: str, root: int, passage: Passage, bar: int, floor: int, apex: int) -> bool:
    """Whether every FREE rank of `passage` has a pitch at `bar` under `root`."""
    if passage.figure == _FALL:
        return voiced(key=key, root=root, bass=passage.bass, floor=floor, apex=apex)
    return bool(other_pitches(members=realised_triad(key=key, root=root), passage=passage, bar=bar, floor=floor,
                              apex=apex))


def walker_holds(*, key: str, root: int, passage: Passage, bar: int) -> bool:
    """Condition (1): `root`'s chord holds the walker's note at `bar` of a pin passage."""
    return passage.walker[bar - passage.first_bar] % PITCH_CLASSES in realised_triad(key=key, root=root)


def frame_admits(*, keys: tuple[str, ...], passages: tuple[Passage, ...], anchors: dict[int, str], floor: int,
                 apex: int) -> dict[int, frozenset[int]]:
    """Bar -> the roots it admits, for every bar a passage covers or an anchor fixes. `keys` is each bar's key
    (index 0 is bar 1); `anchors` maps a section's first bar to its degree numeral."""
    out: dict[int, frozenset[int]] = {}
    for bar, numeral in anchors.items():
        out[bar] = frozenset({natural_scale(parse_key(keys[bar - 1]))[NUMERALS.index(numeral)]})
    for passage in passages:
        for bar in range(passage.first_bar, passage.last_bar + 1):
            key = keys[bar - 1]
            roots = out.get(bar, frozenset(natural_scale(parse_key(key))))
            out[bar] = frozenset(r for r in roots if ranks_hold(
                key=key, root=r, passage=passage, bar=bar, floor=floor, apex=apex) and (
                passage.figure == _FALL or walker_holds(key=key, root=r, passage=passage, bar=bar)))
    return out


def guarded_bars(*, passages: tuple[Passage, ...]) -> frozenset[int]:
    """Every fall bar but each fall passage's first."""
    return frozenset(bar for p in passages if p.figure == _FALL for bar in range(p.first_bar + 1, p.last_bar + 1))


def plain_bars(*, bars: int, applied: Iterable[tuple[int, int]]) -> frozenset[int]:
    """Every bar outside the (first, last) spans that may carry an applied dominant."""
    return frozenset(range(1, bars + 1)) - {bar for first, last in applied for bar in range(first, last + 1)}
