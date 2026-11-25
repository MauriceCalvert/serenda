"""Admit bindings against the resolved form and surface's physical requirements."""

from common.constants import INSTRUMENTS_DIR, NOTATION_MAX_NATIVES
from common.constants_formation import HOME_KINDS_DRAWN
from common.domain_brief import ResolvedBrief
from common.domain_formation_binding import FormationBinding
from common.section_parts import section_parts
from driver_scoring import scoring_from_formation
from playability.playability_hand_reach import reach_bodies
from playability.playability_part_reach import part_reaches
from playability.playability_schema_loader import load_instrument_reach


class IncompatibleScoring(AssertionError):
    """A brief cannot be realised with the chosen instruments and layout."""


def assert_scoring_compatible(*, brief: ResolvedBrief, binding: FormationBinding | None) -> None:
    if brief.genre == "violin_prelude":
        _assert_solo_sonata(binding)
    if binding is None:
        return
    grips = brief.surface is not None and brief.surface.grip == "lockstep"
    sectional = brief.composition_model == "sectional" and brief.genre != "capriccio"
    if brief.composition_model == "manual_pedal" and not _has_manual_pedal_roles(binding):
        raise IncompatibleScoring("This form needs distinct actuators for the two manual lines and an assigned bass actuator.")
    if brief.composition_model == "ground_variation" and brief.voice_count == 4:
        _assert_four_part_ground(binding)
    if not grips and not sectional:
        return
    scoring = scoring_from_formation(binding)
    if grips:
        hands = part_reaches(scoring)
        if (len(binding.formation.bodies) != 1 or len(scoring.assignments) != 2 or len(hands) != 2
                or hands[0].hand.name == hands[1].hand.name):
            raise IncompatibleScoring("This surface needs two parts assigned to separate hands on one keyboard.")
    if sectional:
        roles = section_parts(scoring=scoring)
        homes = all(binding.formation.parts[part].home.kind in HOME_KINDS_DRAWN
                    for part in (roles.lead, *roles.inner))
        bodies = reach_bodies(scoring)
        if not (roles.inner and homes and any(set(scoring.assignments) == set(body.voices) for body in bodies)):
            raise IncompatibleScoring("This form needs one hand-spanned keyboard with drawn lead and inner registers.")

def _has_manual_pedal_roles(binding: FormationBinding) -> bool:
    scoring = scoring_from_formation(binding)
    roles = section_parts(scoring=scoring)
    if not roles.inner or not binding.rows[roles.foundation].actuators:
        return False
    manuals = {}
    for part in (roles.lead, *roles.inner):
        row = binding.rows[part]
        reach = load_instrument_reach(INSTRUMENTS_DIR / f"{row.instrument}.yaml")
        body = binding.formation.parts[part].body
        manuals[part] = {(body, actuator.name) for actuator in reach.actuators
                         if actuator.name in row.actuators and actuator.span is not None}
    return (all(manuals.values())
            and any(upper != lower for upper in manuals[roles.lead] for lower in manuals[roles.inner[-1]]))


def _assert_four_part_ground(binding: FormationBinding) -> None:
    """The repeating foundation has its own player or actuator throughout a four-part ground."""
    if any(len(body.order) > NOTATION_MAX_NATIVES and not body.staff_of
           for body in binding.formation.bodies):
        raise IncompatibleScoring("A four-voice ground needs an explicit staff assignment for bodies with more than two parts.")
    foundation = binding.formation.foundation()
    part = binding.formation.parts[foundation]
    actuators = set(binding.rows[foundation].actuators)
    shared = any(
        other.body == part.body and (not actuators or actuators.intersection(row.actuators))
        for index, (other, row) in enumerate(zip(binding.formation.parts, binding.rows, strict=True))
        if index != foundation
    )
    if shared:
        raise IncompatibleScoring("A four-voice ground needs its own player or actuator for the repeating bass.")


def _assert_solo_sonata(binding: FormationBinding | None) -> None:
    """A solo sonata uses one instrument and excludes keyboards and harp."""
    if binding is not None and len(binding.rows) == 1:
        reach = load_instrument_reach(INSTRUMENTS_DIR / f"{binding.rows[0].instrument}.yaml")
        if len(reach.actuators) == 1 and reach.actuators[0].span is None:
            return
    raise IncompatibleScoring("Solo Sonata requires one solo instrument other than keyboard or harp.")
