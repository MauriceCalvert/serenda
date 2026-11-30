"""Applied-dominant resolution, pedal brake and authentic close."""
from fractions import Fraction

from common.domain_model_parts import PITCH_CLASSES
from composition_model.thematic_itinerary_gestures import head
from composition_model.thematic_itinerary_harmony import fifth
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_stages import Keyboard, Player
from composition_model.thematic_itinerary_windows import cadence_bounds
from theory.grid_harmony import dominant_triad_pcs, natural_scale_pcs
from theory.harmony_scale import parse_key

_SEVENTH = 10


def connector(player: Keyboard, stop: Stop, start: Fraction, end: Fraction) -> None:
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
    part = stop.station.lead
    for figure in player.rule["brake"]:
        player.motif("dominant brake echo", part, start + figure["at"], stop.key,
                     head(player.subject, Fraction(figure["head_beats"])), Fraction(figure["scale"]))
        part = player.partner(part)


def cadence(player: Keyboard, stop: Stop, end: Fraction) -> None:
    tonic, dominant = parse_key(stop.key)[0], parse_key(fifth(stop.key))[0]
    leader, partner = player.partner(stop.station.lead), stop.station.lead
    preparation, release = cadence_bounds(end, Fraction(1), player.rule["close"])
    approach, held = release - preparation, end - release
    leading = (tonic - 1) % PITCH_CLASSES  # lawcheck: L028 pitch-class fold
    leading_pitch = player.hold("cadential leading tone", leader, preparation, approach, leading)
    player.hold("cadential arrival", leader, release, held, tonic, target=leading_pitch + 1)
    bass = player.hold("cadential dominant", stop.station.bass, preparation, approach, dominant)
    tonic_target = bass - ((dominant - tonic) % PITCH_CLASSES)  # lawcheck: L028 pitch-class fold
    player.hold("cadential tonic", stop.station.bass, release, held, tonic, target=tonic_target)
    _, second, third, _, fifth_pc, *_ = natural_scale_pcs(stop.key)
    player.hold("cadential counterline", partner, preparation, approach, second)
    player.hold("final third", partner, release, held, third)
    player.hold("final fifth", player.rule["counter_two_part"], release, held, fifth_pc)
