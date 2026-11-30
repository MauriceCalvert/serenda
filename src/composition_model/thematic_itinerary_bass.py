"""Walking connections between planned roots in a thematic itinerary."""
from fractions import Fraction

from common.constants import PIECE_STEP_MAX_SEMITONES
from common.domain_model_parts import PITCH_CLASSES
from common.domain_thematic_itinerary import ItineraryLine
from composition_model.thematic_itinerary_gestures import tones
from composition_model.thematic_itinerary_seating import Seating, attacks
from theory.grid_harmony import natural_scale_pcs


def _steps(start: int, end: int, scale: tuple[int, ...]) -> tuple[int, ...]:
    direction = 1 if end > start else -1
    route = (start, *(p for p in range(start + direction, end, direction)
                      if p % PITCH_CLASSES in scale), end)  # lawcheck: L028 pitch-class fold
    return route if all(abs(b - a) <= PIECE_STEP_MAX_SEMITONES for a, b in zip(route, route[1:])) else ()


def bass(*, seat: Seating, part: str, start: Fraction, end: Fraction, root: int,
         destination: int, key: str, divisions: int, pulse: int, avoid: int | None = None) -> int:
    """Carry the root in the bass register and make an uninterrupted scale link into the next stop."""
    scale = tuple(pc for pc in natural_scale_pcs(key) if pc != avoid)
    target = seat.registers["bass"][part]
    candidates = sorted(seat.roots(part, root), key=lambda p: abs(p - target))
    for anchor in candidates:
        route = _steps(anchor, destination, scale)
        if not route:
            continue
        # Leave the held part of the station at the latest onset from which
        # the stepwise connection fits. A long connection starts correspondingly earlier.
        step = Fraction(1, divisions)
        moving = route[1:-1]
        departure = end - len(moving) * step
        if departure <= start:
            continue
        pulses = [(at, min(pulse, departure - at), 0)
                  for i in range(0, int(departure - start) + 1, pulse)
                  if (at := start + i) < departure]
        line = tones([(at - start, length, interval) for at, length, interval in pulses]
                     + [(departure - start + i * step, step, pitch - anchor)
                        for i, pitch in enumerate(moving)])
        options = seat.options("walking bass", part, start, root, line, target=anchor)
        for option in options:
            if option.root != anchor or not _lowest(seat, option):
                continue
            seat.lines.append(option)
            return anchor
    assert False, f"No walking connection from pitch class {root} to MIDI {destination} in {key}"


def _lowest(seat: Seating, line: ItineraryLine) -> bool:
    other = tuple(a for placed in seat.lines for a in attacks(placed))
    return all(a.pitch < b.pitch for a in attacks(line) for b in other
               if a.start < b.end and a.end > b.start)
