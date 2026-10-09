"""Which closes a phrase may draw, given the roots already stated around it (#0527).

A close is appended verbatim, so the walk cannot repair it: where a phrase has no free bar (a key region
shorter than its close -- 32 of the phrases in the 60 measured plans) its close abuts the bar before it,
and where a later pass fixes the bars after it (the final prep, a seam pivot on its own last bar) the
close abuts those; and where a FIXED root stands on the bar before a close inside a longer phrase, the close abuts
that (toccata.md S6s.5). Measured on master, two tails sounded one root twice that way (F/6, F/17: a region's
close landing on the prep's V/V root). So a phrase draws only from the menu rows whose SOUNDING form --
fixed roots applied -- is legal inside the run of stated bars it joins (`fixed_roots.legal_after`): the
support is conditioned, never reweighted (L021; `phrase_plan._weighted` still refuses an empty one).

One run CLOSES a phrase by itself: the final prep's V/V -> V is V -> I of the home key's dominant, so a
phrase in that key whose last bar abuts it arrives there and draws no close of its own
(`closed_by_fixed`). Measured 1 plan in 30 (F/6: a one-bar C region before F's prep, whose only closing
roots are home V, which the final approach forbids, and home II, the V/V's own root).
"""
from __future__ import annotations

from typing import Mapping

from planner.fixed_roots import FixedRoot, legal_after
from theory.grid_harmony import natural_scale_pcs

_TONIC, _DOMINANT = 1, 5


def fitting_closes(
    *, closes: tuple[tuple[tuple[str, tuple[int, ...]], int], ...], start: int, bars: int, key: str,
    stated: Mapping[int, FixedRoot], fixed: Mapping[int, FixedRoot], max_root_run: int,
) -> tuple[tuple[tuple[str, tuple[int, ...]], int], ...]:
    """The rows of *closes* a phrase of *bars* bars at *start* in *key* may draw: those whose sounding
    close is legal after the roots *stated* immediately before its first sounding bar (where that bar is
    FREE the walk's lookahead owns the junction; where it is stated -- the bar before a phrase with no
    free bar, or a FIXED root inside the phrase, toccata.md S6s.5: C/1000's close I on the bar after the
    opening's fixed I -- no walk can repair it) and before the *fixed* roots immediately after it."""
    return tuple(
        ((name, degrees), weight) for (name, degrees), weight in closes
        if legal_after(history=(), run=[
            *_stated_before(bar=start + max(0, bars - len(degrees)) - 1, stated=stated),
            *_sounding_close(degrees=degrees, start=start, bars=bars, key=key, fixed=fixed),
            *_fixed_after(bar=start + bars, fixed=fixed)], max_root_run=max_root_run))


def closed_by_fixed(*, start: int, bars: int, key: str, fixed: Mapping[int, FixedRoot]) -> bool:
    """Whether the fixed roots after this phrase state its key's V -> I on an approach-guarded bar (the
    final prep's V/V -> V, heard in the home dominant), so the phrase arrives on them."""
    first: FixedRoot | None = fixed.get(start + bars)
    second: FixedRoot | None = fixed.get(start + bars + 1)
    if first is None or second is None or first.approach is None:
        return False
    pcs: tuple[int, ...] = natural_scale_pcs(key=key)
    return (natural_scale_pcs(key=first.key)[first.degree - 1] == pcs[_DOMINANT - 1]
            and natural_scale_pcs(key=second.key)[second.degree - 1] == pcs[_TONIC - 1])


def close_bars(
    *, degrees: tuple[int, ...], start: int, bars: int, key: str, fixed: Mapping[int, FixedRoot],
) -> dict[int, FixedRoot]:
    """Absolute bar -> the root a drawn close states there, as it sounds (fixed roots applied)."""
    roots: list[FixedRoot] = _sounding_close(degrees=degrees, start=start, bars=bars, key=key, fixed=fixed)
    return dict(zip(range(start + bars - len(roots), start + bars), roots))


def _sounding_close(
    *, degrees: tuple[int, ...], start: int, bars: int, key: str, fixed: Mapping[int, FixedRoot],
) -> list[FixedRoot]:
    """The close as it sounds: its degrees on the phrase's last bars, truncated from the front, each
    overridden by the fixed root on its bar (a pivot sounds on the close's last bar)."""
    kept: tuple[int, ...] = degrees[max(0, len(degrees) - bars):]
    first: int = start + bars - len(kept)
    return [fixed.get(first + i, FixedRoot(key=key, degree=d)) for i, d in enumerate(kept)]


def _stated_before(*, bar: int, stated: Mapping[int, FixedRoot]) -> list[FixedRoot]:
    """The run of stated roots ending on *bar* (empty where *bar* is free)."""
    run: list[FixedRoot] = []
    while bar in stated:
        run.insert(0, stated[bar])
        bar -= 1
    return run


def _fixed_after(*, bar: int, fixed: Mapping[int, FixedRoot]) -> list[FixedRoot]:
    """The run of fixed roots from *bar* on, up to the first bar no later pass fixes."""
    run: list[FixedRoot] = []
    while bar in fixed:
        run.append(fixed[bar])
        bar += 1
    return run
