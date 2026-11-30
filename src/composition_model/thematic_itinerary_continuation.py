"""Seat countersubject continuations around existing device statements."""
from fractions import Fraction

from composition_model.thematic_itinerary_exhibition import Exhibition
from composition_model.thematic_itinerary_rules import Stop
from composition_model.thematic_itinerary_windows import DisplayWindow


def continue_lines(ex: Exhibition, stop: Stop, window: DisplayWindow, lead: str) -> None:
    """Carry independent countersubjects across the tails of the device statements."""
    parts = (lead, ex.partner(lead), ex.policy["counter_parts"][stop.station.bass])
    step = Fraction(ex.policy["continuation_step"])
    for offset, name, part in zip(ex.policy["continuation_offsets"], ex.policy["continuation_lines"], parts, strict=True):
        who = ex.seat.parts[part]
        at = window.start + Fraction(offset)
        while at + step <= window.end:
            existing = tuple(a for a in ex.seat.within(at, window.end)
                             if a.voice == who and a.start < window.end and at < a.end)
            occupied = next((a for a in existing if a.start <= at), None)
            if occupied is not None:
                at = occupied.end
                continue
            until = min((a.start for a in existing), default=window.end)
            speed = max(window.scale, Fraction(ex.policy["continuation_scale"]))
            span = min(until - at, Fraction(ex.policy["continuation_length"]) * speed)
            if span >= step and ex.say(f"Continuation of {name}", name, part, at, stop.key, speed,
                                       limit=span / speed, degree=window.degree, tail=True,
                                       target=ex.seat.registers[part]):
                break
            at += step
