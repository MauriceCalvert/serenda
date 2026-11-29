"""THE RULER: a period in the plan's entry list, measured in subject lengths (W1 layout settle).

Bob's sentence made falsifiable. After the exposition *"the subject returns in G every three bars,
like a clock striking"*; Bach never writes three equal gaps longer than a subject (fact 5: 0 of 29
works, on the ruled population and on `all`, at any tolerance up to 1/4 of a subject).

**The statistic.** The plan's whole entry list -- exposition, development, peroration -- with its
gaps in SUBJECT LENGTHS (SL). A RUN is consecutive gaps above `PILE_BAND + EQUAL_GAP_TOLERANCE`,
each within the tolerance of the run's FIRST gap. A gap at or below that band is exempt: it is the
mine's own `pile` class (gap <= subject) widened by the tolerance, and an exposition chain or a
pile IS equal spacing, which Bach writes. Bars compared with Bach's bars were never commensurate
across his subjects of 1/2 to 6 3/8 bars, which is why this replaced the bar-bin envelope check.

**Journey runs are named, not hidden.** A gap is FORCED when it runs from the first bar of a
development area too short to seat anything beside its arrival cell to the next arrival (or the
peroration). No draw of W1's can move an arrival, so a run whose gaps are ALL forced belongs to the
key planner's journey: traced, never conditioned. Every other run is W1's.

**The bound is data, never a literal.** Bach's longest run over the slice, computed by the SAME
statistic from the committed `entry_spacing.yaml` (the ruled population, each work's gaps over its
own subject). A slice promoted later brings its own bound.
"""
from __future__ import annotations

from collections.abc import Sequence
from fractions import Fraction
from functools import cache
from pathlib import Path

from planner.development_links import _MINED, _TABLE, _document, _subject_bars

# The widest tolerance at which fact 5 does not change: a mechanism parameter (D018), in SL.
EQUAL_GAP_TOLERANCE: Fraction = Fraction(1, 4)
# The mine's own `pile` class, in SL: a gap at or below one subject length.
PILE_BAND: Fraction = Fraction(1)
# An area shorter than this many smallest blocks seats its arrival cell and nothing else.
_BLOCKS_BESIDE_THE_ARRIVAL: int = 2


def equal_gap_run(
    *, gaps_sl: Sequence[Fraction], forced: frozenset[int] = frozenset(),
) -> tuple[int, int]:
    """(the longest W1 run, the longest JOURNEY run) of *gaps_sl*, gaps in subject lengths.

    *forced* holds the indices of the forced gaps (`forced_gaps`). A run with any unforced gap is
    W1's; a run of forced gaps alone is the journey's. Every start is tried, so the longest run is
    found whatever precedes it -- a run is anchored on its own first gap, never on its
    predecessor's."""
    assert all(0 <= index < len(gaps_sl) for index in forced), (
        f"forced gap indices {sorted(forced)} fall outside the {len(gaps_sl)} gaps")
    band: Fraction = PILE_BAND + EQUAL_GAP_TOLERANCE
    w1: int = 0
    journey: int = 0
    for start, first in enumerate(gaps_sl):
        end: int = start
        while end < len(gaps_sl) and gaps_sl[end] > band and (
                abs(gaps_sl[end] - first) <= EQUAL_GAP_TOLERANCE):
            end += 1
        forced_lead: int = next(
            (i - start for i in range(start, end) if i not in forced), end - start)
        journey = max(journey, forced_lead)
        if forced_lead < end - start:
            w1 = max(w1, end - start)
    return w1, journey


def pile_spacing_reserve(
    *, waves: tuple[int, ...], entry_bars: int, floor: int, slice_name: str,
) -> int:
    """Extra bars that let the final wave's episode break a forced equal-gap run.

    Within each wave, entries abut. Between waves, the episode is fixed at the
    floor. The last episode can vary, so reserve enough room for its gap to
    differ from the preceding wave gaps by more than the ruler's tolerance.
    """
    if len(waves) == 1:
        return 0
    floor_gap: Fraction = Fraction(entry_bars + floor, entry_bars)
    gaps: list[Fraction] = [
        gap for entries in waves for gap in (*([Fraction(1)] * (entries - 1)), floor_gap)
    ]
    bound: int = bach_bound(slice_name=slice_name)
    if equal_gap_run(gaps_sl=gaps)[0] <= bound or equal_gap_run(gaps_sl=gaps[:-1])[0] > bound:
        return 0
    return int(EQUAL_GAP_TOLERANCE * entry_bars) + 1


def forced_gaps(
    *, bars: Sequence[int], area_starts: Sequence[int], area_lengths: Sequence[int],
    arrivals: Sequence[int], minimum: int,
) -> frozenset[int]:
    """The indices of the FORCED gaps of the entry list *bars*: a gap from the first bar of a
    development area shorter than `2 x minimum` to the next of *arrivals* (the key arrivals and
    the peroration). Such an area can seat its arrival cell and nothing else."""
    assert len(area_starts) == len(area_lengths), (
        f"{len(area_starts)} area starts against {len(area_lengths)} area lengths")
    assert all(a < b for a, b in zip(bars, bars[1:])), (
        f"the entry bars {list(bars)} are not strictly ascending: merge entries at one bar into "
        f"one onset, as the corpus mine does")
    assert minimum >= 1, f"a minimum block of {minimum} bars"
    short: frozenset[int] = frozenset(
        start for start, length in zip(area_starts, area_lengths)
        if length < _BLOCKS_BESIDE_THE_ARRIVAL * minimum)
    out: set[int] = set()
    for index, (a, b) in enumerate(zip(bars, bars[1:])):
        following: list[int] = [bar for bar in arrivals if bar > a]
        if a in short and following and b == min(following):
            out.add(index)
    return frozenset(out)


@cache
def bach_bound(*, slice_name: str, path: Path | None = None) -> int:
    """Bach's longest equal-gap run over the slice: the max over its works of `equal_gap_run`, each
    work's ruled gaps over its own subject. Nothing is forced in a Bach work -- the statistic
    whole."""
    doc: dict = _document(slice_name=slice_name, path=path)
    where: str = str(path if path is not None else _MINED / slice_name / _TABLE)
    ruling: str = doc["population"]["population_ruling"]
    runs: list[int] = []
    for work, data in sorted(doc["per_work"].items()):
        subject: Fraction = _subject_bars(work=work, data=data, where=where)
        series: object = (data.get(ruling) or {}).get("gaps_bars")
        assert isinstance(series, list), f"{where}: {work} carries no `{ruling}.gaps_bars` list"
        runs.append(equal_gap_run(gaps_sl=[Fraction(str(g)) / subject for g in series])[0])
    bound: int = max(runs)
    assert bound >= 1, (
        f"{where}: no work has a single gap above {PILE_BAND + EQUAL_GAP_TOLERANCE} of its "
        f"subject, so the ruler would refuse every development gap -- re-mine the slice "
        f"(`tools/research/mine_entry_spacing.py --slice {slice_name}`)")
    return bound
