"""Stage the subject, two countersubjects and their device ledger on fixed hands."""
from fractions import Fraction

from common.constants import SCORE_GRID
from common.domain_thematic_itinerary import ItineraryLine
from common.note_event import NoteEvent
from composition_model.thematic_itinerary_adapter import options
from composition_model.thematic_itinerary_countermotion import admits_figure
from composition_model.thematic_itinerary_harmony import fifth
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_seating import attacks
from composition_model.thematic_itinerary_subject_scan import Complex, Device, _prefix
from composition_model.thematic_itinerary_windows import DisplayWindow
from composition_model.thematic_itinerary_stages import Keyboard
from theory.metre import bar_length, beat_length


class Exhibition(Keyboard):
    def __init__(self, keyboard: Keyboard, material: Complex, policy: dict, metre: tuple[int, int]) -> None:
        super().__init__(keyboard.seat, keyboard.rule)
        self.complex = material
        self.policy = policy
        self.beat = beat_length(metre)
        self.per_bar = bar_length(metre) / self.beat
        self.clock = Fraction(policy["reference_beats"]) / bar_length(material.pair.metre)
        self.triples = tuple(d for d in material.devices if len(d.lines) == 3)
        self.strettos = tuple(d for prefix in ("Mirror stretto @ ", "Direct stretto @ ")
                              for d in material.devices if d.name.startswith(prefix))
        self.exchanges = tuple(next(d for d in material.devices if _prefix(d.name, interval))
                               for interval in policy["exchanges"])

    def solo(self, name: str) -> tuple[NoteEvent, ...]:
        return next(d.lines[0] for d in self.complex.devices if d.name == name)

    def say(self, role: str, name: str, part: str, start: Fraction, key: str, scale: Fraction,
            *, limit: Fraction | None = None, target: int | None = None, mirror: bool = False,
            degree: int = 1, tail: bool = False, end_at: Fraction | None = None) -> bool:
        source = self.solo(name)
        if tail and limit is not None:
            end = source[-1].onset + source[-1].duration
            cut = max(source[0].onset, end - limit / self.clock)
            source = tuple(e for e in source if e.onset >= cut)
            if not source:
                return False
            origin = source[0].onset
            source = tuple(e._replace(onset=e.onset - origin) for e in source)
        if end_at is not None:
            offsets = (e.onset * self.clock for e in source)
            if sum(1 for offset in offsets if limit is None or offset < limit) < 2:
                return False
            duration = (source[-1].onset + source[-1].duration) * self.clock
            at = end_at - min(duration, limit if limit is not None else duration) * scale
            if at < start:
                return False
            start = at
        seats = options(self.seat, role=role, part=part, start=start, line=source, key=key, degree=degree,
                        clock=self.clock, speed=scale, limit=limit, target=target, mirror=mirror)
        placed = next((candidate for candidate in seats if self.admits(candidate)), None)
        if placed is None:
            return False
        self.seat.lines.append(placed)
        return True

    def admits(self, line: ItineraryLine) -> bool:
        figure = tuple(attacks(line))
        if any((point * self.beat / SCORE_GRID).denominator != 1
               for a in figure for point in (a.start, a.end)):
            return False
        memory = Fraction(self.policy.get("continuation_memory", 6))
        nearby = self.seat.within(figure[0].start - memory, figure[-1].end + memory)
        return admits_figure(figure, nearby, self.per_bar)

    def _batch(self, placements: tuple[list[ItineraryLine], ...], index: int = 0) -> bool:
        if index == len(placements):
            return True
        for line in (candidate for candidate in placements[index] if self.admits(candidate)):
            part = next(name for name, voice in self.seat.parts.items() if voice == line.voice)
            variants = self.seat.options(line.role, part, line.start, line.root, line.tones, line.scale, target=line.root)
            if line not in variants:
                continue
            self.seat.lines.append(line)
            if self._batch(placements, index + 1):
                return True
            self.seat.lines.pop()
        return False

    def device(self, device: Device, stop: Stop, window: DisplayWindow, lead: str,
               *, speed: Fraction, roles: tuple[str, ...] = ()) -> bool:
        partner = self.partner(lead)
        left = self.policy["counter_parts"][stop.station.bass]
        width = max(e.onset + e.duration for line in device.lines for e in line) * self.clock
        scales = (speed, *(Fraction(s) for s in self.policy["device_scales"]))
        for scale in dict.fromkeys(scales):
            if scale > speed or width * scale > window.end - window.start:
                continue
            part_lines = zip((lead, partner, left), device.lines)
            placements = tuple(options(self.seat, role=roles[i] if roles else device.name, part=part,
                                       start=window.start, line=line, key=stop.key, degree=window.degree,
                                       clock=self.clock, speed=scale) for i, (part, line) in enumerate(part_lines))
            if all(placements) and self._batch(placements):
                return True
        return False

    def opening(self, stop: Stop, start: Fraction, window: DisplayWindow, *, per_bar: int) -> bool:
        rule = self.rule["opening"]
        lead, answer = stop.station.lead, self.partner(stop.station.lead)
        left = self.policy["counter_parts"][stop.station.bass]
        home, dominant = stop.key, fifth(stop.key)
        answer_at = start + rule["answer"]
        answer_end = answer_at + max(e.onset + e.duration for e in self.solo("Subject")) * self.clock
        cs1_at = answer_end + self.policy["answer_rest_bars"] * per_bar
        return (self.say("subject augmentation", "Subject", lead, start, home, Fraction(self.rule["augmentation"]))
                and self.say("real answer", "Subject", answer, answer_at, dominant, Fraction(1))
                and self.say("CS1 entrance", "Countersubject 1", lead, cs1_at, dominant, Fraction(2))
                and self.say("CS2 entrance", "Countersubject 2", left, start + rule["counter_two"], dominant, Fraction(2),
                             limit=Fraction(rule["four_parts"] - rule["counter_two"], 2))
                and self.device(self.triples[0], stop, window, lead, speed=Fraction(1),
                                roles=("subject reference", "CS1", "CS2")))
