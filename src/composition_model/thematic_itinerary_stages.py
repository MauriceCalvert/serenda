"""Exposition, sequential exchanges, and the closing gestures of a thematic itinerary."""
from dataclasses import dataclass
from fractions import Fraction

from composition_model.thematic_itinerary_gestures import Weights, chord_intervals, head, tones, voice
from composition_model.thematic_itinerary_harmony import fifth
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_seating import Seating
from theory.harmony_scale import parse_key


@dataclass(frozen=True)
class Player:
    seat: Seating
    subject: Weights
    cs1: Weights
    cs2: Weights
    rule: dict
    home: str

    def motif(self, role: str, part: str, start: Fraction, key: str,
              cell: Weights, scale: Fraction = Fraction(1), *, target: int | None = None) -> None:
        self.seat.place(role, part, start, parse_key(key)[0], voice(cell, chord_intervals(key)), scale, target=target)

    def partner(self, lead: str) -> str:
        voice = self.seat.parts[lead]
        return next(p for p, v in self.seat.parts.items() if self.seat.bodies[v] != self.seat.bodies[voice]
                    and self.seat.scoring.assignments[v].sounding_high == self.seat.scoring.assignments[voice].sounding_high)

    def hold(self, role: str, part: str, start: Fraction, length: Fraction, pc: int,
             *, target: int | None = None) -> int:
        return self.seat.place(role, part, start, pc, tones(((Fraction(0), length, 0),)), target=target).root


def exposition(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    rule, key = player.rule, stop.key
    layout = rule["opening"]
    lead, counter_two = stop.station.lead, rule["counter_two_part"]
    answer = player.partner(lead)
    aug = Fraction(rule["augmentation"])
    assert layout["answer"] < aug * sum(length for _, length, _ in player.subject)
    player.motif("subject augmentation", lead, start, key, player.subject, aug)
    player.motif("real answer", answer, start + layout["answer"], fifth(key), player.subject)
    player.motif("CS2 entrance", counter_two, start + layout["counter_two"], fifth(key),
                 head(player.cs2, Fraction(rule["head_beats"])))
    four = start + layout["four_parts"]
    assert start + layout["answer"] + sum(length for _, length, _ in player.subject) <= four
    player.motif("subject reference", lead, four, key, player.subject)
    player.motif("CS1", answer, four, key, player.cs1)
    player.motif("CS2", counter_two, four, key, player.cs2)
    continuation = start + layout["continuation"]
    if continuation + rule["head_beats"] <= end:
        player.motif("answering fragment", answer, continuation, key, head(player.subject, Fraction(rule["head_beats"])))


def exchange(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    lead, speed, key = stop.station.lead, stop.station.speed, stop.key
    partner = player.partner(lead)
    head_beats = Fraction(player.rule["head_beats"])
    fragment = head(player.subject, head_beats)
    answer = head(player.cs1, head_beats)
    spacing = Fraction(player.rule["exchange_spacing"])
    delay = speed * Fraction(player.rule["exchange_reply_delay"])  # lawcheck: L028 time scaling of an offset in felt beats
    duration = speed * head_beats  # lawcheck: L028 time scaling of head length in felt beats
    entry = start
    tail = Fraction(player.rule["walk_tail"])
    while entry + delay + duration <= end - tail:  # lawcheck: L028 all quantities are measured in felt beats
        player.motif("traded head", lead, entry, key, fragment, speed)
        player.motif("traded counterpoint", partner, entry + delay, key, answer, speed)
        entry += spacing
        lead, partner = partner, lead


def handoff(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    player.motif("minor handoff head", stop.station.lead, start, stop.key,
                 head(player.subject, Fraction(player.rule["head_beats"])),
                 target=player.seat.registers["handoff_head"])
    answer = start + player.rule["head_beats"]
    player.motif("minor reply", player.rule["upper_reply"], answer, stop.key,
                 head(player.cs1, min(end - answer - 1, Fraction(player.rule["head_beats"]))))


def recall(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    key, lead = stop.key, stop.station.lead
    phrase = head(player.subject, Fraction(player.rule["head_beats"]))
    player.motif("tonic recall augmentation", lead, start, key, phrase, Fraction(player.rule["augmentation"]))
    reply = Fraction(player.rule["recall_reply"])
    player.motif("recall reply", player.partner(lead), start + reply, key,
                 head(player.subject, min(end - start - reply - 2, Fraction(player.rule["head_beats"]))))
