"""The sectional plan's ADAGIO BODY layout (docs/Tier3_Design/toccata.md S6h.3): the key areas the drawn `adagio_body`
row tours after the opening, their bars, whether the top runs into the close, and the key journey they make.

- **Areas.** The row's key areas in Bach's order and whole bars (read per bar over his body, summing to `body_bars`).
  An area under `_MIN_AREA_BARS` joins the area before it (the first joins the next): each key region holds a phrase.
  A body not ending home gains a home area of `_HOME_BARS`, so the tonic is heard before the close.
- **Keys.** A minor home takes the labels as they are (every row's Adagio is minor); a major home maps each by its
  FUNCTION (`_MAJOR_OF`: the relative to the relative, the subdominant to the subdominant, ...).
- **The approach.** The last `APPROACH_BARS` of the final home area, where the row's top runs FASTER into the close
  than over its body (S6h.1 rule 5: 4/6); `None` where it does not (915/2 slows into its close).
- **Journey.** `(1, home)`, then each area's first bar where its key changes: the sweep and the opening are home.

A pure function of the draw and the home key (A005): `SectionalModel.plan_spine` and `build_spans` read the same.
"""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction

from planner.body_witnesses import BodyRow
from planner.key_journey_resolver import resolve_journey
from planner.support_plan import runner_value

APPROACH_BARS: int = 2          # the top runs into the home close over the body's last two bars (S6h.1 rule 5)
_MIN_AREA_BARS: int = 2         # a key region holds a phrase: two bars at least
_HOME_BARS: int = 3             # an appended home area: the tonic heard, then the approach's two bars (critique 15)
_TONIC: str = "i"
_MAJOR_OF: dict[str, str] = {"i": "I", "III": "vi", "iv": "IV", "v": "V", "bVI": "ii", "VII": "iii"}


@dataclass(frozen=True)
class BodyArea:
    key: str                    # the area's key, e.g. "Bb" or "Dm"
    start_bar: int              # its first real bar, 1-based
    bars: int


def merged_areas(areas: tuple[tuple[str, int], ...]) -> list[tuple[str, int]]:
    """*areas* with every area under `_MIN_AREA_BARS` joined to the one before (the first to the next), and equal
    neighbours merged."""
    out: list[list] = []
    pending: int = 0
    for label, bars in areas:
        if bars < _MIN_AREA_BARS and out:
            out[-1][1] += bars
            continue
        if bars < _MIN_AREA_BARS:
            pending += bars
            continue
        if out and out[-1][0] == label:
            out[-1][1] += bars + pending
        else:
            out.append([label, bars + pending])
        pending = 0
    assert out and not pending, f"key areas {areas} hold no area of {_MIN_AREA_BARS} bars to join the short ones to"
    return [(label, bars) for label, bars in out]


def body_areas(*, row: BodyRow, home: str, start_bar: int) -> tuple[BodyArea, ...]:
    """The body's key areas from *start_bar* (module docstring)."""
    areas: list[tuple[str, int]] = merged_areas(row.key_areas)
    if areas[-1][0] != _TONIC:
        areas.append((_TONIC, _HOME_BARS))
    major: bool = not home.endswith("m")
    keys: list[str] = resolve_journey(home_key=home, journey=[_MAJOR_OF[a] if major else a for a, _b in areas])
    out: list[BodyArea] = []
    bar: int = start_bar
    for key, (_label, n) in zip(keys, areas):
        out.append(BodyArea(key=key, start_bar=bar, bars=n))
        bar += n
    assert out[-1].key == home, f"the body's last area is in {out[-1].key}, not home ({home}): the close is home's"
    return tuple(out)


def tonic_area(*, home: str, start_bar: int) -> tuple[BodyArea, ...]:
    """The body of a capriccio whose body's process is the suite's NEXT movement (the `imitation` idiom,
    toccata_implement.md S4e): the home tonic heard, then the approach -- the appended home area's `_HOME_BARS`."""
    return (BodyArea(key=home, start_bar=start_bar, bars=_HOME_BARS),)


def approach_value(*, row: BodyRow, bar: Fraction) -> Fraction | None:
    """The top's value in the approach, where it runs faster than over the body (module docstring); else None."""
    body: Fraction = runner_value(onsets=row.top_onsets, bar=bar)
    run: Fraction = runner_value(onsets=sum(row.approach_onsets) / len(row.approach_onsets), bar=bar)
    return run if run < body else None


def body_journey(*, areas: tuple[BodyArea, ...], home: str) -> list[tuple[int, str]]:
    """The piece's key journey (module docstring)."""
    out: list[tuple[int, str]] = [(1, home)]
    for a in areas:
        if a.key != out[-1][1]:
            out.append((a.start_bar, a.key))
    return out
