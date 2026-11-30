"""Seat several self-stretto waves inside the display's harmonic windows."""
from fractions import Fraction

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import ItineraryLine
from composition_model.thematic_itinerary_gestures import head, voice
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_seating import attacks
from composition_model.thematic_itinerary_stages import Player
from composition_model.thematic_itinerary_windows import DisplayWindow, chord_offsets, chord_root


def _certified(lead: ItineraryLine, follower: ItineraryLine) -> bool:
    intervals = [abs(a.pitch - b.pitch) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
                 for a in attacks(lead) for b in attacks(follower) if a.start < b.end and a.end > b.start]
    return bool(intervals) and set(intervals) <= PIECE_CONSONANT_SEMITONE_CLASSES


def stretto(player: Player, stop: Stop, window: DisplayWindow, lead: str, *,
            first: bool) -> tuple[ItineraryLine, ...]:
    """Admit the thematic pair and the left-hand answer as one playable window."""
    key, speed = stop.key, stop.station.speed
    root = chord_root(key, window.degree)
    chord = chord_offsets(key, window.degree)
    melody = voice(player.subject, chord)
    cs = voice(head(player.cs2, Fraction(player.rule["head_beats"])), chord)
    entry = "diminished stretto" if first else "climax stretto"
    partner = player.partner(lead)
    counter = player.rule["counter_two_part"]
    for call in player.seat.options(f"{entry} lead", lead, window.start, root, melody, speed):
        player.seat.lines.append(call)
        for delay in map(Fraction, player.rule["stretto_delays"]):
            followers = player.seat.options(f"{entry} answer", partner, window.start + delay, root, melody, speed)
            for response in (r for r in followers if _certified(call, r)):
                player.seat.lines.append(response)
                companions = player.seat.options("stretto counterpoint" if first else "climax counterpoint", counter,
                                                 response.start, root, cs, speed)
                if companions:
                    player.seat.lines.append(companions[0])
                    return call, response, companions[0]
                player.seat.lines.pop()
        player.seat.lines.pop()
    assert False, f"No certified full stretto in {key} at felt beat {window.start}"
