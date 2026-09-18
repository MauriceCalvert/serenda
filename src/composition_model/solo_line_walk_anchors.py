"""The roots each bar of the solo line's walk admits: the architecture's harmonic ANCHORS (S3a).

`docs/Tier3_Design/cello_prelude.md` S8.11. Split from `solo_line_walk_rules` (M008), which adds the bar-line
rules. Every anchor was read off both models' hand grids, and `tests/analysis/cello_prelude_walk_rules_test.py`
re-reads Bach's own downbeat roots through them:

  * every bar: the natural-scale roots of its key -- the degrees the mined tables are counted in;
  * bar 1 and the final bar: the tonic;
  * the FINAL CADENCE: V on the bar before the arch's close, the tonic on the close's first bar;
  * every bar of a static pedal, and the dominant block's first bar: V;
  * the first bar of a pedal run whose harmony changes: a root whose triad holds the pedal;
  * the apex bar: a root whose triad holds the apex;
  * a region's first bar: a PIVOT, a root diatonic in the key it leaves as well as the key it enters;
  * the arch's pedal block and close: only the degrees the model's own block and close use.

Each anchor narrows a bar's roots on its own, so two that disagree leave none and the plan refuses rather than
one silently overruling the other.
"""
from __future__ import annotations

from common.domain import ModelPlan
from theory.harmony_scale import MAJOR_SCALE_ST, MINOR_SCALE_ST

NUMERALS: tuple[str, ...] = ("I", "II", "III", "IV", "V", "VI", "VII")
_TONIC = 1
_DOMINANT = 5
_TRIAD = (0, 2, 4)                  # scale steps of a triad above its root
_SCALE_STEPS = 7
_PITCH_CLASSES = 12
_CLOSE = "close"                    # the arch type the final cadence arrives on


def token(*, root: int, key: tuple[int, str]) -> str | None:
    """A root's degree numeral in `key`, as the mined tables read it; None off the natural scale. The mines
    number a root by the corpus's `decorate_music.degree`, whose UNINFLECTED degrees are exactly the major
    and the natural-minor scale steps -- so the index in `natural_scale` is the same numeral, read without
    reaching up into the corpus layer (A009)."""
    scale = natural_scale(key)
    return NUMERALS[scale.index(root)] if root in scale else None


def admitted(*, plan: ModelPlan, keys: list[tuple[int, str]], regions: list[int]) -> list[tuple[int, ...]]:
    """The roots every bar admits, in bar order (index 0 is bar 1)."""
    close = next(a for a in plan.arch if a.name == _CLOSE)
    out = []
    for bar in range(1, plan.bars + 1):
        roots = _admitted(plan=plan, bar=bar, keys=keys, cadence=close.first_bar)
        if bar > 1 and regions[bar - 1] != regions[bar - 2]:
            roots &= set(natural_scale(keys[bar - 2]))
        assert roots, f"{plan.model}: bar {bar} admits no root in {keys[bar - 1]}; its anchors contradict each other"
        out.append(tuple(sorted(roots)))
    return out


def _admitted(*, plan: ModelPlan, bar: int, keys: list[tuple[int, str]], cadence: int) -> set[int]:
    key = keys[bar - 1]
    roots = set(natural_scale(key))
    if bar in (1, plan.bars, cadence):
        roots &= {_degree_root(key, _TONIC)}
    if bar in (cadence - 1, plan.pedals[plan.block].first_bar):
        roots &= {_degree_root(key, _DOMINANT)}
    if any(p.first_bar <= bar <= p.last_bar for p in plan.pedals if not p.changes_harmony):
        roots &= {_degree_root(key, _DOMINANT)}
    for pedal in (p for p in plan.pedals if p.changes_harmony and p.first_bar == bar):
        roots = {r for r in roots if pedal.pitch_class in _triad(r, key)}
    if bar == plan.apex.bars[0]:
        roots = {r for r in roots if plan.apex.pitch_class in _triad(r, key)}
    for name, degrees in plan.phase_degrees:
        if any(a.name == name and a.first_bar <= bar <= a.last_bar for a in plan.arch):
            roots = {r for r in roots if token(root=r, key=key) in degrees}
    return roots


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
