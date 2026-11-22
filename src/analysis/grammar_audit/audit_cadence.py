"""Construct a voicing of one chord across scored parts and carry its declared pedal."""
from fractions import Fraction
from typing import NamedTuple

from analysis.grammar_audit.audit_cells import Cell, OCTAVE
from analysis.grammar_audit.audit_types import Attack, parse_time


class TonicPedal(NamedTuple):
    attack: Attack
    end: Fraction


def _integer(value: object) -> int:
    assert type(value) is int, f"invalid integer {value!r}"
    return value


def _rows(value: object, size: int) -> tuple[list[object], ...]:
    assert isinstance(value, list), f"expected a voicing list, got {value!r}"
    assert all(isinstance(row, list) and len(row) == size for row in value), f"expected {size} fields"
    return tuple(value)


def cadence_attacks(data: dict[str, object]) -> tuple[tuple[Attack, ...], tuple[TonicPedal, ...]]:
    pcs = data["pitch_classes"]
    assert isinstance(pcs, list) and len(pcs) >= 3, "a cadence declares its chord"
    chord = frozenset(_integer(pc) for pc in pcs)
    assert len(chord) == len(pcs) and all(0 <= pc < OCTAVE for pc in chord), pcs
    bass_pc = _integer(data["pedal_class"])
    assert bass_pc in chord, "declared pedal pitch class is outside the cadence chord"
    origin = parse_time(data["arrival"])
    voices: list[Cell] = []
    for part, pitch, count, offset, step in _rows(data["voicing"], 5):
        part_id, anchor, tones = _integer(part), _integer(pitch), _integer(count)
        start, spread = origin + parse_time(offset), parse_time(step)
        assert 0 < tones <= len(chord) and anchor % OCTAVE in chord and origin <= start and spread >= 0, (
            "cadence voice must walk the given chord from its stated anchor")
        voices.append(Cell("cadence voicing", Attack(part_id, start, anchor), spread, tones, 1, chord))
    pedals = tuple(TonicPedal(Attack(_integer(part), parse_time(at), _integer(pitch)), parse_time(end))
                   for part, pitch, at, end in _rows(data.get("pedal", []), 4))
    assert all(pedal.attack.pitch % OCTAVE == bass_pc and pedal.attack.at < origin < pedal.end
               for pedal in pedals), "each pedal must carry the declared chord tone into the cadence"
    return tuple(attack for voice in voices for attack in voice.render()), pedals
