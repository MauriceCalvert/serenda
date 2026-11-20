"""Report a spun figure's foreground recurrence across ownership changes."""

from collections import defaultdict

from common.domain import FormalPlan, GestureCell, Note
from theory.voice_line import voice_lines
from tracer import Tracer


def _direction(interval: int) -> int:
    return (interval > 0) - (interval < 0)


def _statements(*, notes: list[Note], cell: GestureCell) -> int:
    """Count non-overlapping statements with the base attack rhythm and contour."""
    size = len(cell.durations)
    expected = tuple(map(_direction, cell.intervals))
    attacks = tuple(cell.durations[:-1])
    count = skip = 0
    for start in range(len(notes) - size + 1):
        if start < skip:
            continue
        window = notes[start:start + size]
        if tuple(b.onset - a.onset for a, b in zip(window, window[1:])) != attacks:
            continue
        if tuple(_direction(b.pitch - a.pitch) for a, b in zip(window, window[1:])) == expected:
            count += 1
            skip = start + size
    return count


def trace_foreground_recurrence(
    *, notes: list[Note], plan: FormalPlan, runners: dict[int, int] | None, tracer: Tracer,
) -> None:
    """Trace the recurrence of a planned foreground cell across hands."""
    if not runners:
        return
    bars: dict[int, list[Note]] = defaultdict(list)
    for voice, line in voice_lines(notes=notes).items():
        for note in line:
            bar = note.onset // plan.bar_length + 1
            if runners.get(bar) == voice:
                bars[bar].append(note)
    spans = {
        bar: spec.spun_cell
        for spec in plan.figurations
        for bar in range(spec.start_bar, spec.start_bar + spec.bars)
        if spec.spun_cell is not None
    }
    for cell in dict.fromkeys(spans.values()):
        matches = {bar: _statements(notes=bars[bar], cell=cell)
                   for bar in spans if spans[bar] == cell}
        occupied = [bar for bar, count in matches.items() if count]
        tracer.trace_report(
            f"Foreground cell {cell.intervals}: {sum(matches.values())} base-rhythm statements "
            f"in {len(occupied)} of {len(matches)} planned bars, across parts; bars {occupied}")
