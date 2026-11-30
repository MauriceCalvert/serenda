"""Plan an audible, seated self-stretto over a full-station bass."""
from dataclasses import replace
from fractions import Fraction

from common.constants import PIECE_CONSONANT_SEMITONE_CLASSES
from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import ItineraryLine
from composition_model.thematic_itinerary_gestures import chord_intervals, head, voice
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_seating import attacks
from composition_model.thematic_itinerary_stages import Player, exchange
from theory.harmony_scale import parse_key


def _certified(lead: ItineraryLine, follower: ItineraryLine) -> bool:
    intervals = [(a.pitch - b.pitch) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
                 for a in attacks(lead) for b in attacks(follower) if a.start < b.end and a.end > b.start]
    return bool(intervals) and set(intervals) <= PIECE_CONSONANT_SEMITONE_CLASSES


def climax(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    key, lead, speed = stop.key, stop.station.lead, stop.station.speed
    partner = player.partner(lead)
    root = parse_key(key)[0]
    melody = voice(player.subject, chord_intervals(key))
    call = player.seat.place("diminished stretto lead", lead, start, root, melody, speed)
    for delay in map(Fraction, player.rule["stretto_delays"]):
        options = player.seat.options("diminished stretto answer", partner, start + delay, root, melody, speed)
        follower = next((l for l in options if _certified(call, l)), None)
        if follower is not None:
            player.seat.lines.append(follower)
            break
    else:
        assert False, f"No certified self-stretto in {key} at itinerary beat {start}"
    episode = start + Fraction(player.rule["peak_exchange"])
    counter = player.rule["counter_two_part"]
    player.motif("stretto counterpoint", counter, follower.start, key,
                 head(player.cs2, Fraction(player.rule["head_beats"])), speed)
    follow_on = replace(stop, station=replace(stop.station, lead=partner))
    exchange(player, follow_on, episode, end)
