"""The global stereo rule: every consort voice's pan is DERIVED here, never authored (operator rulings
2026-09-16: "consorts should always be well spread stereo", a single keyboard "Spread by register", "make
these as global rules, applied everywhere"). docs/Tier4_Specs/render_mix.md section 5.3.

A BODY is one physical instrument: every voice naming the same ``instrument`` stem -- a keyboard's hands, or
the one violin of a consort that gives it two voices -- for every shipped consort the grouping its formation's
bodies give the scoring (``Instrument.body``). Register order is the canonical SEAT (``common.voice_layout``:
the first seat is the highest, the last the bass, the foundation part a keyboard consort's row puts on the
left hand), so a body
ranks by its highest voice, and one body's voices must be adjacent seats. A KEYBOARD is a body whose
instrument declares two or more actuators (``is_keyboard``, the one test every consort rule reads). Only a
SOUNDING voice belongs to a body: a ``placeholder`` voice (a compose-time partner the consort is not
auditioned with, ``violin_solo``'s cello) belongs to none, places nothing, and sits centre.

- S1, one body. With two or more actuators (a keyboard's hands) its voices spread by register: the bass at
  ``-_KEYBOARD_SPREAD`` (left), the treble at ``+_KEYBOARD_SPREAD`` (right), the voices between evenly
  spaced. With one actuator (one violin) every voice sits centre.
- S2, two bodies: the upper body left, the lower right, each ``_BODY_SIDE`` out.
- S3, three bodies: the two upper left and right (the higher on the left), the lowest -- the bass -- centre.
- Four or more bodies: refused; no rule is defined yet.

In a consort of several bodies every voice of a body shares its position: the hands are not spread.
"""
from common import voice_layout
from mix.consort_actuators import instrument_actuator_names
from mix.consort_descriptor import Consort

_KEYBOARD_SPREAD: float = 0.35
_BODY_SIDE: float = 0.5
_CENTRE: float = 0.0
# Each body's position by the consort's body count, the highest body first (S2, S3).
_BODY_POSITIONS: dict[int, tuple[float, ...]] = {
    2: (-_BODY_SIDE, _BODY_SIDE),
    3: (-_BODY_SIDE, _BODY_SIDE, _CENTRE),
}


def consort_bodies(consort: Consort) -> tuple[tuple[int, ...], ...]:
    """The consort's sounding bodies, the highest first, each as its voices' seats, the highest first."""
    seats: tuple[int, ...] = voice_layout.dense(voice_count=len(consort.voices)).present
    bodies: dict[str, list[int]] = {}
    for seat in seats:
        if consort.voices[seat].placeholder:
            continue
        bodies.setdefault(consort.voices[seat].instrument, []).append(seat)
    assert bodies, (
        f"consort {consort.name!r}: every voice is a placeholder, so nothing sounds; unmark the voices "
        f"the consort is auditioned with")
    for instrument, members in bodies.items():
        adjacent: list[int] = list(range(members[0], members[0] + len(members)))
        assert members == adjacent, (
            f"consort {consort.name!r}: the voices on {instrument!r} sit at seats {members}, split by "
            f"another instrument's or a placeholder voice. A body's voices must be adjacent in register (index 0 highest) "
            f"for the stereo and balance rules to place it; reorder the voices")
    return tuple(tuple(members) for members in bodies.values())


def is_keyboard(consort: Consort, body: tuple[int, ...]) -> bool:
    """Whether the body's instrument declares two or more actuators (a keyboard's hands)."""
    return len(instrument_actuator_names(consort.voices[body[0]].instrument)) > 1


def derive_pans(consort: Consort) -> tuple[float, ...]:
    """Every voice's pan, voice-index-ordered, by the rule for the consort's body count."""
    bodies: tuple[tuple[int, ...], ...] = consort_bodies(consort)
    pans: list[float] = [_CENTRE] * len(consort.voices)
    if len(bodies) == 1:
        for seat, pan in zip(bodies[0], _spread_one_body(consort, bodies[0])):
            pans[seat] = pan
        return tuple(pans)
    assert len(bodies) in _BODY_POSITIONS, (
        f"consort {consort.name!r} has {len(bodies)} instrument bodies "
        f"{[consort.voices[body[0]].instrument for body in bodies]}; no stereo rule is defined yet for "
        f"four or more bodies (render_mix.md section 5.3 rules one, two and three). Ask the operator "
        f"for one before binding this consort")
    for body, position in zip(bodies, _BODY_POSITIONS[len(bodies)]):
        for seat in body:
            pans[seat] = position
    return tuple(pans)


def _spread_one_body(consort: Consort, body: tuple[int, ...]) -> tuple[float, ...]:
    """S1, the body's pans in seat order: a keyboard's voices spread treble right to bass left; a
    single-actuator body centred."""
    if not is_keyboard(consort, body) or len(body) == 1:
        return (_CENTRE,) * len(body)
    step: float = 2 * _KEYBOARD_SPREAD / (len(body) - 1)
    return tuple(_KEYBOARD_SPREAD - step * rank for rank in range(len(body)))
