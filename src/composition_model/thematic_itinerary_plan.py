"""Place the themed windows and their bass connections before emitting the score."""
from fractions import Fraction
from itertools import pairwise

from common.domain import ResolvedBrief, Scoring
from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import ItineraryLine
from composition_model.thematic_itinerary_bass import bass
from composition_model.thematic_itinerary_cadence import brake, cadence, connector
from composition_model.thematic_itinerary_gestures import material
from composition_model.thematic_itinerary_harmony import fifth
from composition_model.thematic_itinerary_rules import Stop, itinerary, rules
from composition_model.thematic_itinerary_seating import Seating, attacks
from composition_model.thematic_itinerary_stages import Player, exchange, exposition, handoff, recall
from composition_model.thematic_itinerary_stretto import climax
from rng import RngSource
from theory.harmony_scale import parse_key
from theory.metre import bar_length, beat_length


def _amount(brief: ResolvedBrief) -> int:
    return int(bar_length(brief.metre) / beat_length(brief.metre))


def _at(stop: Stop, per_bar: int) -> Fraction:
    return Fraction((stop.start - 1) * per_bar)


def _root(stop: Stop) -> int:
    key = fifth(stop.key) if stop.station.kind == "applied" else stop.key
    return parse_key(key)[0]


def _walk(player: Player, stops: tuple[Stop, ...], per_bar: int, divisions: int) -> None:
    rule = player.rule
    last = stops[-1]
    start = _at(last, per_bar)
    end = start + last.bars * per_bar
    anchors = {line.role: line.root for line in player.seat.lines}
    destination = bass(seat=player.seat, part=last.station.bass, start=start, end=end - 2, root=_root(last),
                       destination=anchors["cadential dominant"], key=last.key, divisions=divisions,
                       pulse=rule["bass_pulse"]["recall"])
    pairs = tuple(pairwise(stops))
    for index in reversed(range(len(pairs))):
        stop, next_stop = pairs[index]
        start, end = _at(stop, per_bar), _at(next_stop, per_bar)
        kind, part = stop.station.kind, stop.station.bass
        if kind == "brake":
            destination = anchors["dominant pedal"]
            continue
        key = stops[index - 1].key if kind == "applied" else stop.key
        avoid = (_root(next_stop) - 2) % PITCH_CLASSES if kind == "applied" else None  # lawcheck: L028 pitch-class fold
        if kind == "exposition":
            start += rule["opening"]["four_parts"]
        destination = bass(seat=player.seat, part=part, start=start, end=end, root=_root(stop),
                           destination=destination, key=key, divisions=divisions, pulse=rule["bass_pulse"][kind],
                           avoid=avoid)
        if kind == "exposition":
            original = _at(stop, per_bar)
            bass(seat=player.seat, part=part, start=original + rule["opening"]["bass"], end=start,
                 root=parse_key(fifth(stop.key))[0], destination=destination, key=key, divisions=divisions, pulse=1)


def plan_lines(brief: ResolvedBrief, scoring: Scoring, rng: RngSource) -> tuple[ItineraryLine, ...]:
    policy = rules(brief.plan_models)
    stops = itinerary(brief)
    per_bar = _amount(brief)
    beat = beat_length(brief.metre)
    divisions = int(beat / Fraction(1, brief.metre[1]))  # lawcheck: L028 beat duration divided by the notated subdivision duration
    assert divisions == len(policy.motif["attacks_per_beat"]) + 1, "Expected a compound beat"
    seat = Seating(scoring, policy.register)
    assert all(s.station.lead in seat.parts and s.station.bass in seat.parts for s in stops), (
        "The itinerary requires every lead and bass part on its formation")
    subject, cs1, cs2 = material(policy.motif, rng, divisions)
    player = Player(seat, subject, cs1, cs2, policy.motif, brief.home_key)
    builders = {"exposition": exposition, "exchange": exchange, "applied": connector, "handoff": handoff,
                "climax": climax, "brake": brake, "recall": recall}
    for stop in stops:
        start = _at(stop, per_bar)
        end = start + stop.bars * per_bar
        builders[stop.station.kind](player, stop, start, end)
    cadence(player, stops[-1], end)
    _walk(player, stops, per_bar, divisions)
    _verify(player, stops, per_bar)
    return tuple(sorted(seat.lines, key=lambda line: (line.start, line.voice)))


def _verify(player: Player, stops: tuple[Stop, ...], per_bar: int) -> None:
    lines = player.seat.lines
    roles = {line.role: line for line in lines}
    for names in (("subject augmentation", "real answer"),
                  ("subject reference", "CS1", "CS2", "walking bass"),
                  ("diminished stretto lead", "diminished stretto answer", "stretto counterpoint", "walking bass")):
        others = [roles[name] for name in names if name != "walking bass"]
        start = max(line.start for line in others)
        if "walking bass" in names:
            others.extend(line for line in lines if line.role == "walking bass"
                          and any(a.start <= start < a.end for a in attacks(line)))
        assert len(others) == len(names) and len({l.voice for l in others}) == len(names), (
            f"The window at itinerary beat {start} must use distinct sounding parts for {names}")
        assert all(any(a.start <= start < a.end for a in attacks(line)) for line in others), (
            f"The window at itinerary beat {start} must sound all of {names}")
    applied, resolution = roles["applied leading tone"], roles["applied resolution"]
    assert resolution.root == applied.root + 1
    seventh, lower = roles["applied seventh"], roles["seventh resolution"]
    assert lower.root == seventh.root - 2
    climax_stop = next(s for s in stops if s.station.kind == "climax")
    assert roles["diminished stretto lead"].start == _at(climax_stop, per_bar)
