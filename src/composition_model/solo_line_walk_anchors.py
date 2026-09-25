"""The roots each bar of the solo line's walk admits: the architecture's harmonic ANCHORS (S3a).

`docs/Tier3_Design/cello_prelude.md` S8.11. Split from `solo_line_walk_rules` (M008), which adds the bar-line
rules. Every anchor was read off both models' hand grids (the test re-reading Bach's downbeat roots through them
retired with the model plans, `docs/Tier3_Design/cello_prelude_passage.md` S7.10):

  * every bar: the natural-scale roots of its key -- the degrees the mined tables are counted in;
  * bar 1 and the final bar: the tonic;
  * the FINAL CADENCE: V on the bar before the arch's close, the tonic on the close's first bar;
  * every bar of a static pedal, and the dominant block's first bar: V;
  * the first bar of a pedal run whose harmony changes: a root whose triad holds the pedal;
  * a region's first bar: a PIVOT, a root diatonic in the key it leaves as well as the key it enters;
  * the arch's pedal block and close: only the degrees the model's own block and close use;
  * every bar a LINE ENGINE conditions (`admits`, 1-based): only the roots its own surface can stand on
    there (the passage engine's frame computes them for its pin and `fall` bars, `solo_line_frame_walk`,
    `docs/Tier3_Design/violin_prelude.md` S11.4; the engine composes every genre that names it with
    `line_engine:`). The weave conditions none, so the cello's anchors are the ones above.

Each anchor narrows a bar's roots on its own, so two that disagree leave none and the plan refuses rather than
one silently overruling the other. The computation is `admitted_roots`, which returns a bar left with NONE as
an empty set -- so a line engine's placement search can skip a combination that cannot walk -- and the
refusal is `admitted`, the one `bar_rules` calls: one copy of the anchors, two readers (A007).
"""
from __future__ import annotations

from collections.abc import Mapping

from common.domain import WalkPlan
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST, parse_key

NUMERALS: tuple[str, ...] = ("I", "II", "III", "IV", "V", "VI", "VII")
_TONIC = 1
_DOMINANT = 5
_TRIAD = (0, 2, 4)                  # scale steps of a triad above its root
_SCALE_STEPS = 7
_PITCH_CLASSES = 12
CLOSE_ARCH = "close"                 # the arch type the final cadence arrives on (a frame names it, S11.2)


def token(*, root: int, key: tuple[int, str]) -> str | None:
    """A root's degree numeral in `key`, as the mined tables read it; None off the natural scale. The mines
    number a root by the corpus's `decorate_music.degree`, whose UNINFLECTED degrees are exactly the major
    and the natural-minor scale steps -- so the index in `natural_scale` is the same numeral, read without
    reaching up into the corpus layer (A009)."""
    scale = natural_scale(key)
    return NUMERALS[scale.index(root)] if root in scale else None


def bar_keys(*, plan: WalkPlan) -> tuple[list[tuple[int, str]], list[int]]:
    """Per bar in order (index 0 is bar 1): its key, parsed, and the index of the key region it lies in."""
    regions = [next(i for i, r in enumerate(plan.regions) if r.first_bar <= bar <= r.last_bar)
               for bar in range(1, plan.bars + 1)]
    return [parse_key(plan.regions[i].key) for i in regions], regions


def admitted_roots(*, plan: WalkPlan, keys: list[tuple[int, str]], regions: list[int],
                   admits: Mapping[int, frozenset[int]]) -> list[frozenset[int]]:
    """The roots every bar admits, in bar order (index 0 is bar 1) -- EMPTY at a bar whose anchors contradict
    each other. It never refuses: a placement search reads an empty bar as a combination that cannot walk."""
    assert all(type(bar) is int and 1 <= bar <= plan.bars for bar in admits), (
        f"{plan.model}: `admits` names bars {sorted(admits)}, but the piece's bars are 1-{plan.bars}; "
        f"key it by 1-based bar")
    close = next(a for a in plan.arch if a.name == CLOSE_ARCH)
    out = []
    for bar in range(1, plan.bars + 1):
        roots = _admitted(plan=plan, bar=bar, keys=keys, cadence=close.first_bar, admits=admits)
        if bar > 1 and regions[bar - 1] != regions[bar - 2]:
            roots &= set(natural_scale(keys[bar - 2]))
        out.append(frozenset(roots))
    return out


def admitted(*, plan: WalkPlan, keys: list[tuple[int, str]], regions: list[int],
             admits: Mapping[int, frozenset[int]]) -> list[tuple[int, ...]]:
    """The roots every bar admits, in bar order (index 0 is bar 1); a bar that admits none refuses."""
    found = admitted_roots(plan=plan, keys=keys, regions=regions, admits=admits)
    for bar, roots in enumerate(found, start=1):
        assert roots, (f"{plan.model}: bar {bar} admits no root in {keys[bar - 1]}; its anchors contradict "
                       f"each other{' or the roots the line engine admits there' if bar in admits else ''}")
    return [tuple(sorted(roots)) for roots in found]


def tonic_bars(*, bars: int, cadence: int) -> frozenset[int]:
    """The bars the architecture pins to the TONIC: where the piece opens, arrives and ends."""
    return frozenset({1, bars, cadence})


def dominant_bars(*, pedals: tuple, block: int, cadence: int) -> frozenset[int]:
    """The bars the architecture pins to the DOMINANT: the bar the final cadence is approached from,
    the bar the dominant block opens on, and every bar of a static pedal."""
    found = {cadence - 1, pedals[block].first_bar}
    for pedal in (p for p in pedals if not p.changes_harmony):
        found.update(range(pedal.first_bar, pedal.last_bar + 1))
    return frozenset(found)


def pinned_bars(*, arch: tuple, pedals: tuple, block: int, bars: int) -> frozenset[int]:
    """Every bar whose ROOT the architecture decides, so the walk does not get to.

    ONE AUTHORITY (A007): `_admitted` narrows exactly these to a single degree, and
    `solo_line_devices` reads them so a period-2 run is never seated across one. A device forces a
    link out of every bar it covers, and a bar whose root is already fixed can honour that link only
    by luck -- which is what refused five of the first thirteen seeds the rules-built plan composed,
    each of them a device crossing the cadence, the bar before it, or the dominant block's own first
    bar. It is not a stylistic rule but a feasibility one: the two constraints are on the same bar
    and one of them was drawn without reading the other."""
    cadence = next(span.first_bar for span in arch if span.name == CLOSE_ARCH)
    found = tonic_bars(bars=bars, cadence=cadence) | dominant_bars(pedals=pedals, block=block,
                                                                   cadence=cadence)
    return frozenset(bar for bar in found if 1 <= bar <= bars)


def _admitted(*, plan: WalkPlan, bar: int, keys: list[tuple[int, str]], cadence: int,
              admits: Mapping[int, frozenset[int]]) -> set[int]:
    key = keys[bar - 1]
    roots = set(natural_scale(key))
    if bar in tonic_bars(bars=plan.bars, cadence=cadence):
        roots &= {_degree_root(key, _TONIC)}
    if bar in dominant_bars(pedals=plan.pedals, block=plan.block, cadence=cadence):
        roots &= {_degree_root(key, _DOMINANT)}
    for pedal in (p for p in plan.pedals if p.changes_harmony and p.first_bar == bar):
        roots = {r for r in roots if pedal.pitch_class in _triad(r, key)}
    for name, degrees in plan.phase_degrees:
        if any(a.name == name and a.first_bar <= bar <= a.last_bar for a in plan.arch):
            roots = {r for r in roots if token(root=r, key=key) in degrees}
    return roots & admits[bar] if bar in admits else roots


def natural_scale(key: tuple[int, str]) -> list[int]:
    """The seven pitch classes of `key`'s major or natural-minor scale, tonic first."""
    steps = MAJOR_SCALE_ST if key[1] == "major" else MINOR_SCALE_ST
    return [(key[0] + s) % _PITCH_CLASSES for s in steps]  # lawcheck: L028 pitch-class fold


def _degree_root(key: tuple[int, str], step: int) -> int:
    return natural_scale(key)[step - 1]


def _triad(root: int, key: tuple[int, str]) -> set[int]:
    scale = natural_scale(key)
    at = scale.index(root)
    return {scale[(at + s) % _SCALE_STEPS] for s in _TRIAD}
