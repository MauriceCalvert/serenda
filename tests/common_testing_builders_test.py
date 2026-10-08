"""Phase 0: the `common.testing` DTO builders construct valid objects and never
relax a DTO invariant -- a deliberately invalid override is rejected by the
dataclass `__post_init__`, the falsifier (component_refactor_plan.md Phase 0).
"""
import pytest

from common.domain import (
    CadenceSpec,
    DramaturgicArc,
    EntrySpec,
    EpisodeSpec,
    FigurationSpec,
    FormalPlan,
    GaitVariant,
    GeneratedSubjectPair,
    HarmonicGrid,
    HarmonicSlot,
    Instrument,
    Note,
    PairedSkeleton,
    ResolvedBrief,
    Scoring,
    SubjectZones,
)
from cadence.cadence_policy import CadencePolicy
from cadence.cadence_renderer import CadenceTemplate
from episode.figure_select import Figure
from episode.solver_types import SolverConfig, SolverResult
from playability.playability import ActuatorReach, InstrumentReach, StringGeometry
from humanisation.profile import HumanisationProfile
from humanisation.target import RenderTarget
from common.domain_seat_targets import SeatTargets
from common.testing import dto_builders as db
from common.testing import service_builders as sb


def check_every_builder_constructs_its_declared_dto() -> None:
    """Each builder returns a valid instance of the DTO it names, and every
    public `a_*` builder across both modules is exercised here."""
    cases: list[tuple[object, type]] = [
        (db.a_note(), Note),
        (db.a_instrument(), Instrument),
        (db.a_scoring(), Scoring),
        (db.a_slot(), HarmonicSlot),
        (db.a_grid(), HarmonicGrid),
        (db.a_arc(), DramaturgicArc),
        (db.a_entry_spec(), EntrySpec),
        (db.a_skeleton(), PairedSkeleton),
        (db.a_episode_spec(), EpisodeSpec),
        (db.a_figuration_spec(), FigurationSpec),
        (db.a_textured(spec=db.a_figuration_spec(), scoring=db.a_scoring()), FigurationSpec),
        (db.a_seat_targets(), SeatTargets),
        (db.a_cadence_spec(), CadenceSpec),
        (db.a_variant(), GaitVariant),
        (db.a_zones(), SubjectZones),
        (db.a_pair(), GeneratedSubjectPair),
        (db.a_brief(), ResolvedBrief),
        (db.a_plan(), FormalPlan),
        (db.a_per_voice_reach(bounds={"lo": 40, "hi": 80}), dict),
        (sb.a_figure(), Figure),
        (sb.a_solver_config(), SolverConfig),
        (sb.a_solver_result(), SolverResult),
        (sb.a_cadence_policy(), CadencePolicy),
        (sb.a_cadence_template(), CadenceTemplate),
        (sb.a_profile(), HumanisationProfile),
        (sb.a_target(), RenderTarget),
        (sb.a_geometry(), StringGeometry),
        (sb.a_actuator(), ActuatorReach),
        (sb.a_reach(), InstrumentReach),
    ]
    for obj, dto in cases:
        assert isinstance(obj, dto), f"{dto.__name__} builder returned {type(obj).__name__}"
    exported: set[str] = {
        name for module in (db, sb) for name in dir(module)
        if name.startswith("a_") and callable(getattr(module, name))
    }
    assert len(cases) == len(exported), (
        f"{len(exported)} public builders exist but {len(cases)} exercised; "
        "add the missing builder to this validity sweep"
    )


def check_defaults_are_independent_between_calls() -> None:
    """Mutable defaults are not shared across calls (the frozen-default trap)."""
    a: GeneratedSubjectPair = db.a_pair()
    b: GeneratedSubjectPair = db.a_pair()
    assert a.subject_degrees is not b.subject_degrees
    a.subject_degrees.append(99)
    assert b.subject_degrees == [1, 2, 3, 1], "a builder leaked a shared mutable default"


def check_overrides_flow_through() -> None:
    """A keyword override reaches the constructed DTO field."""
    assert db.a_note(pitch=72).pitch == 72
    assert db.a_grid(slots=(db.a_slot(numeral="V"),)).slots[0].numeral == "V"
    assert db.a_skeleton(source="kadenz").source == "kadenz"


def check_invalid_instrument_tessitura_is_rejected() -> None:
    """An out-of-range tessitura override trips the Instrument assert."""
    with pytest.raises(AssertionError):
        db.a_instrument(tessitura_high=200)


def check_invalid_figuration_lead_part_is_rejected() -> None:
    """A lead_part that is no part index -- negative, or a role name -- trips the FigurationSpec assert."""
    with pytest.raises(AssertionError, match="must be a part index"):
        db.a_figuration_spec(lead_part=-1)
    with pytest.raises(AssertionError, match="must be a part index"):
        db.a_figuration_spec(lead_part="soprano")  # type: ignore[arg-type]


def check_an_episode_following_its_own_lead_is_rejected() -> None:
    """An episode's follower is its lead's companion, another part (nvoice_parts.md S10.6 item 122): a
    follower equal to the lead trips the EpisodeSpec assert; the builder's default follower is the other part."""
    assert (db.a_episode_spec().follower_voice, db.a_episode_spec(lead_voice=1).follower_voice) == (1, 0)
    with pytest.raises(AssertionError, match="its follower is its lead's companion, another part"):
        db.a_episode_spec(lead_voice=1, follower_voice=1)


def check_a_textured_refuses_a_formationless_scoring_of_another_part_count() -> None:
    """Must-reject (K12a, nvoice_parts.md S10.6 item 155): `a_textured` seats through the formation's rules, and a
    formation-less test scoring reads the default keyboard formation -- so a three-part scoring carrying none is
    refused by name, never seated on the default formation's two parts with its third left unplanned."""
    three = db.a_scoring(assignments={v: db.a_instrument(name=f"v{v}") for v in (0, 1, 2)})
    with pytest.raises(AssertionError, match="carries no formation"):
        db.a_textured(spec=db.a_figuration_spec(), scoring=three)


def check_invalid_figure_degrees_are_rejected() -> None:
    """A figure whose degrees do not start at 0 trips the Figure assert."""
    with pytest.raises(AssertionError):
        sb.a_figure(degrees=(1, 2))


def check_invalid_render_target_mode_is_rejected() -> None:
    """An override to an unknown dynamic_mode trips the RenderTarget assert."""
    with pytest.raises(AssertionError):
        sb.a_target(dynamic_mode="bogus")


def check_unknown_override_key_is_rejected() -> None:
    """A non-field override key is a TypeError from dataclasses.replace."""
    with pytest.raises(TypeError):
        sb.a_solver_config(not_a_field=1)
