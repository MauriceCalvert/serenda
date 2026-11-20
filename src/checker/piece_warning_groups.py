"""Group related warnings for the final score report."""

from dataclasses import replace
from fractions import Fraction

from checker.piece_checker_faults import PieceFault


_FAMILIES = {
    "exposed_second": "exposed_second_over_sustain",
    "exposed_second_over_sustain": "exposed_second_over_sustain",
    "beat_octaves": "parallel_perfect",
    "metric_parallels": "parallel_perfect",
    "parallel_perfect": "parallel_perfect",
}


def group_overlapping_warnings(faults: list[PieceFault]) -> list[PieceFault]:
    """Group warnings about one event and keep the distinct readings in its detail."""
    grouped: dict[tuple[str, Fraction, tuple[int, ...]], list[PieceFault]] = {}
    other: list[PieceFault] = []
    for fault in faults:
        family = _FAMILIES.get(fault.kind)
        if fault.severity != "warning" or family is None:
            other.append(fault)
            continue
        grouped.setdefault((family, fault.onset, fault.voices), []).append(fault)
    for (family, _onset, _voices), event in grouped.items():
        if len({fault.kind for fault in event}) == 1:
            other.extend(event)
            continue
        first = next((fault for fault in event if fault.kind == family), event[0])
        detail = " / ".join(dict.fromkeys(f"{fault.kind}: {fault.detail}" for fault in event))
        other.append(replace(first, detail=detail))
    return sorted(other, key=lambda f: (f.onset, f.kind, f.voices))
