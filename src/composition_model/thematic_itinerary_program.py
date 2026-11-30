"""The chronological device programme for the thematic itinerary."""
from fractions import Fraction
from functools import partial

from composition_model.thematic_itinerary_cadence import cadence, connector
from composition_model.thematic_itinerary_continuation import continue_lines
from composition_model.thematic_itinerary_exhibition import Exhibition
from composition_model.thematic_itinerary_rules import Rules, Stop
from composition_model.thematic_itinerary_windows import DisplayWindow, cadence_bounds, display_windows
from theory.harmony_scale import parse_key


def _opening(ex: Exhibition, stop: Stop, start: Fraction, *, per_bar: int) -> bool:
    window_start = start + ex.rule["opening"]["four_parts"]
    window = DisplayWindow(window_start, window_start + ex.policy["reference_beats"], 1, 3, False,
                           Fraction(1), (), (), Fraction(0))
    return ex.opening(stop, start, window, per_bar=per_bar)


def _handoff(ex: Exhibition, stop: Stop, start: Fraction) -> bool:
    beats = Fraction(ex.rule["head_beats"])
    speed = stop.station.speed
    return (ex.say("minor handoff head", "Subject", stop.station.lead, start, stop.key, speed,
                   limit=beats, target=ex.seat.registers["handoff_head"])
            and ex.say("minor CS1 reply", "Countersubject 1", ex.rule["upper_reply"], start + speed,
                       stop.key, speed, limit=beats / 2))


def _brake(ex: Exhibition, stop: Stop, start: Fraction, end: Fraction) -> bool:
    ex.hold("dominant pedal", stop.station.bass, start, end - start, parse_key(stop.key)[0])
    part = stop.station.lead
    for figure in ex.rule["brake"]:
        if not ex.say("dominant subject echo", "Subject", part, start + figure["at"], stop.key,
                      Fraction(figure["scale"]), limit=Fraction(figure["head_beats"])):
            return False
        part = ex.partner(part)
    return True


def _recall(ex: Exhibition, stop: Stop, start: Fraction) -> bool:
    beats = Fraction(ex.rule["head_beats"])
    speed = stop.station.speed
    part = stop.station.lead
    return (ex.say("tonic recall augmentation", "Subject", part, start, stop.key, speed, limit=beats)
            and ex.say("recall CS1", "Countersubject 1", ex.partner(part), start + ex.rule["recall_reply"],
                       stop.key, speed, limit=beats))


def _display(ex: Exhibition, stop: Stop, windows: tuple[DisplayWindow, ...]) -> bool:
    lead = ex.rule["upper_reply"] if stop.station.kind == "handoff" else stop.station.lead
    if stop.station.display == "exchange":
        required = ex.exchanges
    elif stop.station.kind == "climax":
        required = ex.strettos
    else:
        required = ()
    pending = list(required)
    inverted = stop.station.kind == "handoff"
    for index, window in enumerate(windows):
        speed = window.scale
        if inverted and ex.say("subject in contrary motion", "Subject", lead, window.start,
                               stop.key, min(Fraction(3, 2),
                                             (window.end - window.start) / ex.policy["reference_beats"]),
                               mirror=True):
            inverted = False
        elif pending and (stop.station.kind != "climax" or window.stretto or len(pending) == len(windows) - index):
            if ex.device(pending[0], stop, window, lead, speed=speed):
                pending.pop(0)
            elif not _triple(ex, stop, window, lead, index, speed):
                return False
        elif not _triple(ex, stop, window, lead, index, speed):
            return False
        if stop.station.display in ex.policy["developed_stations"]:
            continue_lines(ex, stop, window, lead)
        lead = ex.partner(lead)
    return not pending and not inverted


def _triple(ex: Exhibition, stop: Stop, window: DisplayWindow, lead: str, index: int, speed: Fraction) -> bool:
    triples = ex.triples
    offset = index % len(triples)  # lawcheck: L028 rotate options by panel index
    for device in (*triples[offset:], *triples[:offset]):
        if ex.device(device, stop, window, lead, speed=speed):
            return True
    return False


def stage(ex: Exhibition, stops: tuple[Stop, ...], policy: Rules, per_bar: int, seed: int) -> bool:
    for stop in stops:
        start = Fraction((stop.start - 1) * per_bar)
        end = start + stop.bars * per_bar
        kind = stop.station.kind
        if kind == "applied":
            connector(ex, stop, start, end)
        if kind == "brake" and not _brake(ex, stop, start, end):
            return False
        entrance = {"exposition": partial(_opening, per_bar=per_bar), "handoff": _handoff, "recall": _recall}.get(kind)
        if entrance and not entrance(ex, stop, start):
            return False
        limit = cadence_bounds(end, Fraction(1), policy.motif["close"])[0] if kind == "recall" else end
        windows = display_windows(stop=stop, start=start, end=limit, policy=policy.display, seed=seed)
        if windows and not _display(ex, stop, windows):
            return False
    cadence(ex, stops[-1], end)
    return True
