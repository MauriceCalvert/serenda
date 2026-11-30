"""Local figure admission and counterpoint preference for display runs."""
from collections import defaultdict
from collections.abc import Iterable
from fractions import Fraction
from itertools import pairwise

from checker.piece_checker_parallels import is_parallel_perfect_pair
from checker.repetition_scan import closes_figure_loop, figure_loop_periods, hard_loop_bars, literal_runs
from common.domain_model_parts import PITCH_CLASSES
from composition_model.thematic_itinerary_seating import Attack

Symbol = tuple[int, Fraction]


def symbols(attacks: Iterable[Attack]) -> list[Symbol]:
    return [(a.pitch, a.end - a.start) for a in attacks]


def continues(history: list[Symbol], figure: tuple[Attack, ...]) -> bool:
    """Check each new attack against the same literal figure rule as the score."""
    line = list(history)
    for token in symbols(figure):
        line.append(token)
        if any(closes_figure_loop(symbols=line, period=p) for p in figure_loop_periods(length=len(line))):
            return False
    return True


def admits_figure(candidate: tuple[Attack, ...], occupied: Iterable[Attack], per_bar: Fraction) -> bool:
    first, last = candidate[0].start, candidate[-1].start
    events = sorted((*candidate, *(a for a in occupied if a.voice == candidate[0].voice)),
                    key=lambda a: a.start)
    for start, end, period in literal_runs(symbols(events), per_bar, hard=True):
        if events[start].start > last or events[end - 1].start < first:
            continue
        pitches = {a.pitch for a in events[start:start + period]}
        bars = events[end - 1].start // per_bar - events[start].start // per_bar + 1
        if bars >= hard_loop_bars(distinct_pitches=len(pitches)):
            return False
    return True


def motion_context(sounding: Iterable[Attack], voice: int) -> tuple[tuple[Attack, ...], ...]:
    by_voice: dict[int, list[Attack]] = defaultdict(list)
    for a in sounding:
        if a.voice != voice:
            by_voice[a.voice].append(a)
    return tuple(tuple(sorted(line, key=lambda a: a.start)) for line in by_voice.values())


def _verticals(run: tuple[Attack, ...], other: tuple[Attack, ...]) -> list[tuple[int, int]]:
    times = sorted({a.start for a in run} | {b.start for b in other})
    return [(a.pitch, b.pitch) for t in times
            if (a := next((n for n in run if n.start <= t < n.end), None)) is not None
            if (b := next((n for n in other if n.start <= t < n.end), None)) is not None]


def motion_cost(run: tuple[Attack, ...], context: tuple[tuple[Attack, ...], ...]) -> tuple[int, int]:
    parallels = 0
    doubles = 0
    for other in context:
        verticals = _verticals(run, other)
        parallels += sum(is_parallel_perfect_pair(a1, b1, a2, b2) for (a1, b1), (a2, b2) in pairwise(verticals))
        doubles += sum((a - b) % PITCH_CLASSES == 0 for a, b in verticals)  # lawcheck: L028 pitch-class fold
    return parallels, doubles
