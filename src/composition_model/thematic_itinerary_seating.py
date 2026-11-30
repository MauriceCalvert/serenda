"""Register seats and pre-emission polyphonic window admission."""
from collections.abc import Iterator
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations

from checker.piece_checker_sonority import struck_second
from common.domain import Scoring
from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import GestureTone, ItineraryLine


@dataclass(frozen=True)
class Attack:
    voice: int
    start: Fraction
    end: Fraction
    pitch: int


def attacks(line: ItineraryLine) -> Iterator[Attack]:
    for tone in line.tones:
        start = line.start + tone.offset * line.scale
        yield Attack(line.voice, start, start + tone.length * line.scale, line.root + tone.interval)


def _window_cost(candidate: tuple[Attack, ...], occupied: tuple[Attack, ...],
                 body: dict[int, str], order: set[tuple[int, int]]) -> int | None:
    cost = 0
    for a in candidate:
        for b in occupied:
            if a.end <= b.start or b.end <= a.start:
                continue
            if a.voice == b.voice or a.pitch == b.pitch and body[a.voice] == body[b.voice]:
                return None
            if a.start == b.start and struck_second(a.pitch, b.pitch):
                # Seated textures are chordal. Approaching non-chord bass notes
                # enter between these attacks and get their own stepwise proof.
                return None
            cost += int((a.voice, b.voice) in order and a.pitch <= b.pitch
                        or (b.voice, a.voice) in order and b.pitch <= a.pitch)
    return cost


class Seating:
    """Each admitted gesture keeps one octave. The next gesture has the installed counterpoint in view."""

    def __init__(self, scoring: Scoring, registers: dict) -> None:
        assert scoring.formation is not None
        self.parts = {part.name: i for i, part in enumerate(scoring.formation.parts)}
        self.scoring = scoring
        self.registers = registers
        self.order = set(combinations(sorted(self.parts.values(),
                                             key=lambda v: -registers[scoring.formation.parts[v].name]), 2))
        self.bodies = scoring.voice_bodies()
        self.lines: list[ItineraryLine] = []

    def roots(self, part: str, root: int) -> list[int]:
        hand = self.scoring.assignments[self.parts[part]]
        first = hand.sounding_low + (root - hand.sounding_low) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
        return list(range(first, hand.sounding_high + 1, PITCH_CLASSES))

    def within(self, start: Fraction, end: Fraction) -> Iterator[Attack]:
        for line in self.lines:
            last = line.tones[-1]
            if line.start < end and line.start + (last.offset + last.length) * line.scale > start:
                yield from attacks(line)

    def options(self, role: str, part: str, start: Fraction, pc: int, melody: tuple[GestureTone, ...],
                scale: Fraction = Fraction(1), *, target: int | None = None,
                floor: int | None = None) -> list[ItineraryLine]:
        voice = self.parts[part]
        hand = self.scoring.assignments[voice]
        anchor = self.registers[part] if target is None else target
        if not melody:
            return []
        recovery = Fraction(self.registers["recovery_after"])
        end = start + (melody[-1].offset + melody[-1].length) * scale
        occupied = tuple(self.within(start - recovery, end + recovery))
        options: list[tuple[int, int, ItineraryLine]] = []
        for root in self.roots(part, pc):
            line = ItineraryLine(role, voice, start, root, melody, scale)
            points = tuple(attacks(line))
            if not all(hand.in_range(pitch=a.pitch) for a in points):
                continue
            if floor is not None and any(a.pitch < floor for a in points):
                continue
            cost = _window_cost(points, occupied, self.bodies, self.order)
            if cost is not None and self._recovers(points, occupied):
                options.append((cost, abs(root - anchor), line))
        return [line for _, _, line in sorted(options, key=lambda x: (x[0], x[1], x[2].root))]

    def _recovers(self, points: tuple[Attack, ...], occupied: tuple[Attack, ...]) -> bool:
        if not points:
            return False
        limit = Fraction(self.registers["recovery_after"])
        leap = self.registers["recovery_leap"]
        chain = sorted((*points, *(a for a in occupied if a.voice == points[0].voice)), key=lambda a: a.start)
        return all(b.start - a.start >= limit or abs(b.pitch - a.pitch) <= leap for a, b in zip(chain, chain[1:]))

    def place(self, role: str, part: str, start: Fraction, pc: int, melody: tuple[GestureTone, ...],
              scale: Fraction = Fraction(1), *, target: int | None = None) -> ItineraryLine:
        options = self.options(role, part, start, pc, melody, scale, target=target)
        assert options, f"No playable {role} for {part} at itinerary beat {start}"
        self.lines.append(options[0])
        return options[0]
