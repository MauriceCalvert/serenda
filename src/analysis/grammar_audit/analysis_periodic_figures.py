"""Recover short periodic figures when three separate metric placements agree."""
from collections import defaultdict
from fractions import Fraction

from analysis.grammar_audit.analysis_melodic_paths import SPACINGS
from analysis.grammar_audit.analysis_metre import MetreMap
from analysis.grammar_audit.audit_cells import MIN_CELL_ATTACKS
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack

_MIN_OCCURRENCES = 3
_MIN_PITCHES = 3
Pattern = tuple[int, int, Fraction, tuple[tuple[Fraction, int], ...]]


def _groups(line: tuple[Attack, ...], clock: MetreMap) -> dict[Pattern, list[tuple[Attack, ...]]]:
    groups: dict[Pattern, list[tuple[Attack, ...]]] = defaultdict(list)
    for start in range(len(line) - MIN_CELL_ATTACKS + 1):
        window = line[start:start + MIN_CELL_ATTACKS]
        origin = window[0]
        if origin.at < 0 or len({event.pitch for event in window}) < _MIN_PITCHES:
            continue
        if any(b.at - a.at not in SPACINGS for a, b in zip(window, window[1:])):
            continue
        metre = clock.at(origin.at)
        if metre is None or clock.at(window[-1].at) != metre:
            continue
        bar = Fraction(metre.numerator, metre.denominator)
        phase = (origin.at - metre.at) % bar
        pattern = tuple((event.at - origin.at, event.pitch - origin.pitch) for event in window)
        key = metre.numerator, metre.denominator, phase, pattern
        group = groups[key]
        if not group or group[-1][-1].at < origin.at:
            group.append(window)
    return groups


def periodic_figures(lines: tuple[tuple[Attack, ...], ...], clock: MetreMap) -> tuple[SpanProof, ...]:
    result: list[SpanProof] = []
    for line in lines:
        for (_num, _den, _phase, pattern), windows in _groups(line, clock).items():
            if len(windows) < _MIN_OCCURRENCES:
                continue
            model, *images = windows
            result.append(SpanProof("periodic figure model", model))
            for events in images:
                origin = events[0]
                expected = tuple(Attack(origin.part, origin.at + offset, origin.pitch + interval)
                                 for offset, interval in pattern)
                assert expected == events, "periodic figure differs from source"
                result.append(SpanProof("periodic figure return", expected, model))
    return tuple(result)
