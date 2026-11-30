"""Connect seated contrapuntal devices with overlapping thematic phrases."""
from dataclasses import replace
from fractions import Fraction

from composition_model.thematic_itinerary_exhibition import Exhibition
from composition_model.thematic_itinerary_rules import Rules, Stop
from composition_model.thematic_itinerary_windows import DOMINANT, TONIC, DisplayWindow, cadence_bounds, display_windows


def _pickup(ex: Exhibition, stop: Stop, window: DisplayWindow, join: Fraction,
            part: str, name: str, scales: tuple[Fraction, ...], release_offset: Fraction, changes_key: bool) -> bool:
    reach = Fraction(ex.policy["seam_reach"])
    lo, hi = join - reach, join if changes_key else join + reach / 2
    who = ex.seat.parts[part]
    notes = tuple(a for a in ex.seat.within(lo, hi) if a.voice == who)
    before = max((a.end for a in notes if a.start < join), default=lo)
    after = min((a.start for a in notes if a.start >= join), default=hi)
    start, end = max(lo, before), min(hi, after) - release_offset
    if start >= join or end - start < Fraction(ex.policy["continuation_step"]):
        return False
    for speed in scales:
        limit = (end - start) / speed
        for tail in (True, False):
            if ex.say(f"Linking {name} at scale {speed}", name, part, start, stop.key, speed,
                      limit=limit, degree=window.degree, tail=tail, end_at=end,
                      target=ex.seat.registers[part]):
                if ex.seat.lines[-1].start < join:
                    return True
                ex.seat.lines.pop()
    return False


def weave_joins(ex: Exhibition, stops: tuple[Stop, ...], policy: Rules, per_bar: int, seed: int) -> None:
    """Keep one line in motion as another enters, reserving lighter arrivals at cadences."""
    scales = tuple(Fraction(s) for s in ex.policy["seam_scales"])
    previous = None
    for stop in stops:
        start = Fraction((stop.start - 1) * per_bar)
        end = start + stop.bars * per_bar
        if stop.station.kind == "recall":
            end = cadence_bounds(end, Fraction(1), policy.motif["close"])[0]
        windows = display_windows(stop=stop, start=start, end=end, policy=policy.display, seed=seed)
        lead = stop.station.lead
        for window in windows:
            if previous is not None:
                old_stop, old_window = previous
                if old_stop != stop and window.start > start:
                    old_stop, old_window = stop, replace(old_window, degree=TONIC)
                light_cadence = old_stop.key == stop.key and old_window.degree == DOMINANT and window.degree == TONIC
                parts = (lead, ex.partner(lead), ex.policy["counter_parts"][stop.station.bass])
                for index, (part, name) in enumerate(zip(parts, ex.policy["continuation_lines"], strict=True)):
                    if light_cadence and index:
                        break
                    ordered = (*scales[index:], *scales[:index])
                    release_offset = Fraction(ex.policy["seam_release_offsets"][index])
                    _pickup(ex, old_stop, old_window, window.start, part, name, ordered, release_offset, old_stop.key != stop.key)
            previous = stop, window
            lead = ex.partner(lead)
