"""Place the themed windows and their bass connections before emitting the score."""
from fractions import Fraction

from common.domain import ResolvedBrief, Scoring
from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import ItineraryLine
from composition_model.thematic_itinerary_bass import bass
from composition_model.thematic_itinerary_cadence import brake, cadence, connector
from composition_model.thematic_itinerary_weave import weave_joins
from composition_model.thematic_itinerary_display import display
from composition_model.thematic_itinerary_exhibition import Exhibition
from composition_model.thematic_itinerary_gestures import material
from composition_model.thematic_itinerary_harmony import slots
from composition_model.thematic_itinerary_program import stage
from composition_model.thematic_itinerary_rules import Rules, Stop, itinerary, rules
from composition_model.thematic_itinerary_seating import Seating
from composition_model.thematic_itinerary_stages import Keyboard, Player, exposition, handoff, recall
from composition_model.thematic_itinerary_subject_scan import scan
from composition_model.thematic_itinerary_validation import verify
from composition_model.thematic_itinerary_windows import cadence_bounds, display_windows
from rng import RngSource
from theory.harmony_scale import parse_key
from theory.metre import bar_length, beat_length
from tracer import NULL_TRACER, Tracer


def _at(stop: Stop, per_bar: int) -> Fraction:
    return Fraction((stop.start - 1) * per_bar)


def _walk(player: Keyboard, stops: tuple[Stop, ...], per_bar: int, divisions: int,
          policy: Rules, seed: int) -> bool:
    """Seat the walking chain from the known final bass, working over the score's harmonic windows."""
    unit = Fraction(1)
    opening = policy.motif["opening"]
    anchors = {line.role: line.root for line in player.seat.lines}
    destination = anchors["cadential dominant"]
    for index in reversed(range(len(stops))):
        stop = stops[index]
        start = _at(stop, per_bar)
        end = start + stop.bars * per_bar
        kind, part = stop.station.kind, stop.station.bass
        if kind == "brake":
            destination = anchors["dominant pedal"]
            continue
        key = stops[index - 1].key if kind == "applied" else stop.key
        avoid = (parse_key(stop.key)[0] - 2) % PITCH_CLASSES if kind == "applied" else None  # lawcheck: L028 pitch-class fold
        harmony = tuple(slots(stop=stop, local_key=key, start=start, end=end, beat=unit,
                              motif=policy.motif, display_policy=policy.display, seed=seed))
        first = start + opening["bass"] if kind == "exposition" else start
        last = cadence_bounds(end, unit, policy.motif["close"])[0] if kind == "recall" else end
        groove = policy.motif["bass_divisions"].get(kind, divisions)
        for slot in reversed(harmony):
            low, high = max(slot.start, first), min(slot.end, last)
            if low >= high:
                continue
            pulse = (1 if kind == "exposition" and low < start + opening["four_parts"]
                     else policy.motif["bass_pulse"].get(stop.station.display, policy.motif["bass_pulse"][kind]))
            anchor = bass(seat=player.seat, part=part, start=low, end=high, root=slot.root_pc,
                          destination=destination, key=key, divisions=groove, pulse=pulse, avoid=avoid)
            if anchor is None:
                return False
            destination = anchor
    return True


def plan_lines(brief: ResolvedBrief, scoring: Scoring, rng: RngSource,
               tracer: Tracer = NULL_TRACER) -> tuple[ItineraryLine, ...]:
    policy = rules(brief.plan_models)
    stops = itinerary(brief)
    beat = beat_length(brief.metre)
    per_bar = int(bar_length(brief.metre) / beat)
    divisions = int(beat / Fraction(1, brief.metre[1]))  # lawcheck: L028 beat duration divided by the notated subdivision duration
    if policy.exhibition is not None:
        return _exhibition(brief, scoring, policy, stops, per_bar, divisions, tracer)
    assert divisions == len(policy.motif["attacks_per_beat"]) + 1, "Expected a compound beat"
    seat = Seating(scoring, policy.register)
    assert all(s.station.lead in seat.parts and s.station.bass in seat.parts for s in stops), (
        "The itinerary requires every lead and bass part on its formation")
    subject, cs1, cs2 = material(policy.motif, rng, divisions)
    player = Player(seat, policy.motif, subject, cs1, cs2)
    builders = {"exposition": exposition, "applied": connector, "handoff": handoff,
                "brake": brake, "recall": recall}
    for stop in stops:
        start = _at(stop, per_bar)
        end = start + stop.bars * per_bar
        if builder := builders.get(stop.station.kind):
            builder(player, stop, start, end)
        display_end = cadence_bounds(end, Fraction(1), policy.motif["close"])[0] if stop.station.kind == "recall" else end
        windows = display_windows(stop=stop, start=start, end=display_end, policy=policy.display, seed=brief.seed)
        if windows:
            display(player, stop, windows, policy.display["cascade"])
    cadence(player, stops[-1], end)
    assert _walk(player, stops, per_bar, divisions, policy, brief.seed), "The walking bass needs a playable route."
    verify(player, stops, per_bar)
    return tuple(sorted(seat.lines, key=lambda line: (line.start, line.voice)))


def _exhibition(brief: ResolvedBrief, scoring: Scoring, policy: Rules, stops: tuple[Stop, ...],
                per_bar: int, divisions: int, tracer: Tracer) -> tuple[ItineraryLine, ...]:
    config = policy.exhibition
    assert config is not None
    candidates = scan(tuple(config["reference_metre"]), tuple(config["exchanges"]))
    minimum = len(config["exchanges"]) + 2
    for item in candidates:
        if item.score[0] != minimum or (brief.subject_stem and item.pair.source_stem != brief.subject_stem):
            continue
        keyboard = Keyboard(Seating(scoring, policy.register), policy.motif)
        exhibition = Exhibition(keyboard, item, config, beat_length(brief.metre))
        if not stage(exhibition, stops, policy, per_bar, brief.seed):
            tracer.trace_decision(f"Exhibition candidate {item.pair.source_stem}: device seats unavailable")
            continue
        if not _walk(exhibition, stops, per_bar, divisions, policy, brief.seed):
            tracer.trace_decision(f"Exhibition candidate {item.pair.source_stem}: bass seats unavailable")
            continue
        weave_joins(exhibition, stops, policy, per_bar, brief.seed)
        tracer.trace_decision(f"Exhibition subject {item.pair.source_stem}, reference {item.pair.metre}, rank {item.score}")
        return tuple(sorted(exhibition.seat.lines, key=lambda line: (line.start, line.voice)))
    assert not brief.subject_stem, f"Subject {brief.subject_stem} cannot seat all required devices and bass."
    assert False, "No reference complex seats all of the required counterpoint devices in this itinerary."
