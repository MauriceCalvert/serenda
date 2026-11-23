"""The global stereo rule: every consort voice's pan is DERIVED here, never authored (operator rulings
2026-09-16: "consorts should always be well spread stereo", a single keyboard "Spread by register", "make
these as global rules, applied everywhere"). docs/Tier4_Specs/render_mix.md section 5.3.

A BODY is one performer: the formation's `PartSpec.body` (L004; docs/Tier3_Design/nvoice_parts.md S8.1,
the parts core's K9b), never the instrument -- two flutes are two bodies and two pans, a keyboard's hands
one. The bodies are read in FORMATION order (the order their parts first appear, part index = track), each
body's parts in its `BodySpec.order` (top to bottom); the loader already holds a body's parts contiguous
(`common.formation_rules`), so no adjacency is re-checked here. A KEYBOARD is a body whose instrument declares
two or more actuators and which carries two or more sounding parts (``is_keyboard``, the one test every consort
rule reads: the keyboard test stays on the instrument, nvoice_parts.md S6.1; its part-count half since stage O,
whose organ trio seats three single-line players on one three-actuator instrument). Only a SOUNDING part belongs to a body: a ``placeholder`` voice (a
compose-time partner the consort is not auditioned with, ``violin_isolation``'s cello) belongs to none, places
nothing, and sits centre.

- S1, one body. With two or more actuators (a keyboard's hands) its voices spread by the body's order: the
  last (the foundation) at ``-_KEYBOARD_SPREAD`` (left), the first at ``+_KEYBOARD_SPREAD`` (right), the voices
  between evenly spaced. With one actuator (one violin) every voice sits centre.
- S2, two bodies: the first left, the second right, each ``_BODY_SIDE`` out.
- S3, three bodies: the first two left and right, the third -- the foundation's, the last part's body -- centre.
- S4, four bodies: alternate sides in formation order, outside in -- ``-_FOUR_OUTER``, ``+_FOUR_OUTER``,
  ``-_FOUR_INNER``, ``+_FOUR_INNER`` -- so every adjacent (crossing) pair sits on opposite sides
  (nvoice_parts.md S8.1; decided under the operator's delegation, S10.6 item 5, stage R4, for his
  asynchronous veto: pan is a render measurement Bob cannot take).
- Five or more bodies: refused; no rule is defined yet (the ruling names four positions).

In a consort of several bodies every voice of a body shares its position: the hands are not spread.
"""
from common.domain_formation import Formation
from mix.consort_actuators import instrument_actuator_names
from mix.consort_descriptor import Consort

_KEYBOARD_SPREAD: float = 0.35
_BODY_SIDE: float = 0.5
_CENTRE: float = 0.0
_FOUR_OUTER: float = 0.6
_FOUR_INNER: float = 0.2
# Each body's position by the consort's body count, in formation order (S2, S3, S4).
_BODY_POSITIONS: dict[int, tuple[float, ...]] = {
    2: (-_BODY_SIDE, _BODY_SIDE),
    3: (-_BODY_SIDE, _BODY_SIDE, _CENTRE),
    4: (-_FOUR_OUTER, _FOUR_OUTER, -_FOUR_INNER, _FOUR_INNER),
}


def consort_bodies(consort: Consort, formation: Formation) -> tuple[tuple[int, ...], ...]:
    """The consort's sounding bodies in formation order, each as its sounding parts' indices in the body's order
    (module docstring). *formation* is the one the consort binds, row i = part i (the loader's check,
    `mix.consort_loader._load_consort_object`)."""
    bodies: tuple[tuple[int, ...], ...] = tuple(
        tuple(formation.index(part) for part in formation.body(name).order
              if not consort.voices[formation.index(part)].placeholder)
        for name in dict.fromkeys(p.body for p in formation.parts))
    sounding: tuple[tuple[int, ...], ...] = tuple(body for body in bodies if body)
    assert sounding, (
        f"consort {consort.name!r}: every voice is a placeholder, so nothing sounds; unmark the voices "
        f"the consort is auditioned with")
    return sounding


def is_keyboard(consort: Consort, body: tuple[int, ...]) -> bool:
    """Whether the body is a keyboard's hands: its instrument declares two or more actuators AND it carries two or
    more sounding parts (nvoice_parts.md S6.1). One manual of the organ trio is a single-line player on a
    three-actuator instrument, not a keyboard; a violin's two parts are one actuator's, not a keyboard either."""
    return len(body) > 1 and len(instrument_actuator_names(consort.voices[body[0]].instrument)) > 1


def derive_pans(consort: Consort, formation: Formation) -> tuple[float, ...]:
    """Every voice's pan, voice-index-ordered, by the rule for the consort's body count."""
    bodies: tuple[tuple[int, ...], ...] = consort_bodies(consort, formation)
    pans: list[float] = [_CENTRE] * len(consort.voices)
    if len(bodies) == 1:
        for seat, pan in zip(bodies[0], _spread_one_body(consort, bodies[0])):
            pans[seat] = pan
        return tuple(pans)
    assert len(bodies) in _BODY_POSITIONS, (
        f"consort {consort.name!r} has {len(bodies)} bodies on formation {formation.name!r} "
        f"{[consort.voices[body[0]].instrument for body in bodies]}; no stereo rule is defined yet for "
        f"five or more bodies (render_mix.md section 5.3 rules one to four). Ask the operator for one "
        f"before binding this consort")
    for body, position in zip(bodies, _BODY_POSITIONS[len(bodies)]):
        for seat in body:
            pans[seat] = position
    return tuple(pans)


def _spread_one_body(consort: Consort, body: tuple[int, ...]) -> tuple[float, ...]:
    """S1, the body's pans in its order: a keyboard's voices spread first right to last left; a
    single-actuator body centred."""
    if not is_keyboard(consort, body) or len(body) == 1:
        return (_CENTRE,) * len(body)
    step: float = 2 * _KEYBOARD_SPREAD / (len(body) - 1)
    return tuple(_KEYBOARD_SPREAD - step * rank for rank in range(len(body)))
