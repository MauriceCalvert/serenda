"""Applied-dominant resolution, pedal brake and authentic close."""
from fractions import Fraction

from common.domain_model_parts import PITCH_CLASSES
from composition_model.thematic_itinerary_harmony import fifth
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_stages import Player
from theory.grid_harmony import dominant_triad_pcs
from theory.harmony_scale import parse_key

_SEVENTH = 10


def connector(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    tonic = parse_key(stop.key)[0]
    dominant = parse_key(fifth(stop.key))[0]
    lead = stop.station.lead
    other = player.partner(lead)
    # Both tendencies resolve by semitone or tone within their original hand.
    raised = (tonic - 1) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    leading_pitch = player.hold("applied leading tone", lead, start, end - start, raised)
    seventh = (dominant + _SEVENTH) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    seventh_pitch = player.hold("applied seventh", other, start, end - start, seventh)
    fifth_pc, = dominant_triad_pcs(stop.key) - {dominant, raised}
    player.hold("applied fifth", player.rule["counter_two_part"], start, end - start, fifth_pc)
    minor_third = (seventh_pitch - 2) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    player.hold("applied resolution", lead, end, Fraction(1), tonic, target=leading_pitch + 1)
    player.hold("seventh resolution", other, end, Fraction(1), minor_third, target=seventh_pitch - 2)


def brake(player: Player, stop: Stop, start: Fraction, end: Fraction) -> None:
    root = parse_key(stop.key)[0]
    length = end - start
    player.hold("dominant pedal", stop.station.bass, start, length, root)
    dominant_third = (parse_key(player.home)[0] - 1) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    player.hold("brake", stop.station.lead, start, length / 2, dominant_third)
    player.hold("brake reply", player.partner(stop.station.lead), start + length / 2, length / 2, dominant_third)


def cadence(player: Player, stop: Stop, end: Fraction) -> None:
    tonic, dominant = parse_key(stop.key)[0], parse_key(fifth(stop.key))[0]
    leader, partner = player.partner(stop.station.lead), stop.station.lead
    leading = (tonic - 1) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    leading_pitch = player.hold("cadential leading tone", leader, end - 2, Fraction(1), leading)
    player.hold("cadential arrival", leader, end - 1, Fraction(1), tonic, target=leading_pitch + 1)
    bass = player.hold("cadential dominant", stop.station.bass, end - 2, Fraction(1), dominant)
    tonic_target = bass - ((dominant - tonic) % PITCH_CLASSES)  # lawcheck: L028 pitch-class fold
    player.hold("cadential tonic", stop.station.bass, end - 1, Fraction(1), tonic, target=tonic_target)
    third = (tonic + 4) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    player.hold("final third", partner, end - 1, Fraction(1), third)
