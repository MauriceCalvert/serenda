"""Construct an articulated root-and-fifth figure with register changes."""
from analysis.grammar_audit.analysis_melodic_paths import MelodicPath, SPACINGS, pitch_level
from analysis.grammar_audit.audit_cells import OCTAVE
from analysis.grammar_audit.audit_part_fit import SpanProof
from analysis.grammar_audit.audit_types import Attack

_FIFTH = 7
_COUNTS = (3, 4)


def _figure(events: tuple[Attack, ...]) -> SpanProof | None:
    distances = tuple(right.at - left.at for left, right in zip(events, events[1:]))
    if any(step not in SPACINGS for step in distances):
        return None
    classes = tuple(sorted({event.pitch % OCTAVE for event in events}))
    if len(classes) != 2 or (classes[1] - classes[0]) not in (_FIFTH, OCTAVE - _FIFTH):
        return None
    if events[0].pitch % OCTAVE != events[-1].pitch % OCTAVE:
        return None
    levels = tuple(pitch_level(event.pitch, classes) for event in events)
    moves = tuple(right - left for left, right in zip(levels, levels[1:]))
    if any(not 0 < abs(move) <= len(classes) for move in moves):
        return None
    model = MelodicPath("open fifth figure", events[0], classes, distances, moves)
    result = model.render()
    assert result == events, "open fifth figure differs from its source"
    return SpanProof(model.name, result)


def open_fifths(line: tuple[Attack, ...]) -> tuple[SpanProof, ...]:
    return tuple(figure for count in _COUNTS for start in range(len(line) - count + 1)
                 if (figure := _figure(line[start:start + count])) is not None)
