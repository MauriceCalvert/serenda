"""Plan short upper appoggiaturas in a pinned solo passage."""

from dataclasses import replace
from fractions import Fraction

from common.constants_cadence import OPTIONAL_ORNAMENT_LIMITS
from common.domain import FramePlan, HarmonicGrid, LineNote, Note
from common.domain_instrument import VoiceCapability
from common.domain_metric_grouping import MetricGrouping
from common.ticks import Ticks
from composition_model.solo_line_pitch import degree, natural
from emission.emit import spell_and_emit
from output.ornament_realise import turn_neighbours
from theory.grid_harmony import slot_at
from theory.harmony_scale import parse_key
from theory.metre import bar_length, is_strong_beat_onset
from theory.tempo_seconds import seconds_of
from tracer import Tracer

_ATTACK = Fraction(1, 32)
_HOST = 2 * _ATTACK
_MS_PER_SECOND = 1000


def _eligible(note: Note, *, grid: HarmonicGrid, metre: tuple[int, int],
              compass: tuple[int, int], groupings: tuple[MetricGrouping, ...]) -> bool:
    if note.duration != _HOST or is_strong_beat_onset(onset=note.onset, metre=metre):
        return False
    end = note.onset + note.duration
    if any(group.start < end and note.onset < group.end for group in groupings):
        return False
    slot = slot_at(grid=grid, onset=note.onset)
    neighbours = turn_neighbours(note, slot)
    if end > slot.end or neighbours is None or note.pitch % 12 not in slot.chord_pcs:  # lawcheck: L028 semitone pitch reduced to pitch class
        return False
    upper, _lower = neighbours
    return compass[0] <= upper <= compass[1]


def passage_appoggiaturas(*, plan: FramePlan, line: tuple[LineNote, ...], grid: HarmonicGrid, part: int,
                  capability: VoiceCapability, groupings: tuple[MetricGrouping, ...], rate: str, tempo_bpm: int,
                  tracer: Tracer) -> tuple[LineNote, ...]:
    """Take at most one upper attack per interior pinned bar within the preset budget."""
    limit = OPTIONAL_ORNAMENT_LIMITS[rate]
    if not limit:
        return line
    minimum_ms = capability.appoggiatura_min_attack_ms
    if minimum_ms is None or seconds_of(duration=_ATTACK, tempo_bpm=tempo_bpm) < Fraction(minimum_ms, _MS_PER_SECOND):  # lawcheck: L028 convert the calibrated milliseconds to seconds
        tracer.trace_decision(f"L1 Optional passage appoggiatura omitted at q={tempo_bpm}: attack spacing is unlicensed")
        return line
    metre = plan.draw.metre
    length = bar_length(metre=metre)
    notes = spell_and_emit(raw={part: [(n.onset, n.duration, n.midi, n.degree) for n in line]}, harmonic_grid=grid)
    sites: dict[Ticks, tuple[int, Note]] = {}
    for passage in plan.passages:
        if passage.pin is None:
            continue
        for bar in range(passage.first_bar + 1, passage.last_bar):
            start = (bar - 1) * length
            attacks = [note for note in notes if start <= note.onset < start + length and note.pitch > passage.pin]
            host = next((note for note in attacks if _eligible(
                note, grid=grid, metre=metre, compass=capability.compass, groupings=groupings)), None)
            if host is not None:
                sites[host.onset] = (bar, host)
    replacements: dict[Ticks, tuple[LineNote, ...]] = {}
    by_onset = {Ticks(note.onset): note for note in line}
    for onset in sorted(sites)[:limit]:
        bar, host = sites[onset]
        replacements[onset] = _appoggiatura(note=by_onset[onset], host=host, grid=grid)
        tracer.trace_decision(f"L1 Optional passage appoggiatura: part {part}, bar {bar}, onset {onset}")
    return tuple(attack for note in line for attack in replacements.get(Ticks(note.onset), (note,)))


def _appoggiatura(*, note: LineNote, host: Note, grid: HarmonicGrid) -> tuple[LineNote, LineNote]:
    slot = slot_at(grid=grid, onset=note.onset)
    neighbours = turn_neighbours(host, slot)
    assert neighbours is not None, "the planned appoggiatura needs a stepwise upper auxiliary"
    key = parse_key(slot.local_key)
    upper = natural(neighbours[0], key, frozenset(slot.raised_natural_pcs))
    return (
        LineNote(onset=note.onset, duration=_ATTACK, midi=upper, degree=degree(upper, key)),
        replace(note, onset=note.onset + _ATTACK, duration=_ATTACK),
    )
