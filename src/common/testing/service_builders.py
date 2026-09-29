"""Fixture builders for the value contracts owned by higher layers (Phase 0).

The DTOs the service/shell ports take: SolverConfig (CounterpointSolver), Figure
(FigureSource), CadencePolicy / CadenceTemplate, HumanisationProfile /
RenderTarget (Humaniser), InstrumentReach / StringGeometry (playability). The
loader-backed configs default to the canonical data and apply overrides via
`dataclasses.replace`, which re-runs the DTO `__post_init__` so an invalid
override is still rejected by the DTO rather than smuggled past it. `common` is
infrastructure (A009-exempt), so reaching into the higher-layer modules for their
value types is the same cross-layer reach `common.domain` already makes.
"""
import dataclasses
from fractions import Fraction

from cadence.cadence_policy import CadencePolicy, load_policy
from cadence.cadence_renderer import CadenceTemplate, load_cadence_template
from common.constants import CADENCE_POLICY_PATH, CADENCE_TEMPLATES_PATH, HUMANISATION_DEFAULT_STYLE
from common.formation_binding import load_default_profiles
from episode.figure_select import Figure
from episode.solver_types import SolverConfig, SolverResult, load_solver_config
from playability.playability import ActuatorReach, InstrumentReach, StringGeometry
from humanisation.profile import HumanisationProfile, load_profile
from humanisation.target import RenderTarget
from humanisation.target_loader import load_target


def a_figure(
    *, name: str = "step_fill", degrees: tuple[int, ...] = (0, 1, 2),
    weight: float = 1.0, cadential_safe: bool = True, minor_safe: bool = True,
    requires_leading_tone: bool = False, max_density: str = "medium",
    durations: tuple[Fraction, ...] | None = None, repeatable: bool = True,
) -> Figure:
    """A smooth ascending third-fill melodic figure."""
    return Figure(
        name=name, degrees=degrees, weight=weight, cadential_safe=cadential_safe,
        minor_safe=minor_safe, requires_leading_tone=requires_leading_tone,
        max_density=max_density, durations=durations, repeatable=repeatable,
    )


def a_solver_config(**overrides: object) -> SolverConfig:
    """The canonical solver config with optional field overrides."""
    return dataclasses.replace(load_solver_config(), **overrides)


def a_solver_result(
    *, degrees: tuple[int, ...] = (1, 2, 3),
    pitch_levels: tuple[int, ...] = (0, 1, 2), total_cost: float = 0.0,
    cost_breakdown: tuple[dict[str, float], ...] | None = None,
) -> SolverResult:
    """A canned three-note SolverResult (the CounterpointSolver fake's payload)."""
    return SolverResult(
        degrees=degrees, pitch_levels=pitch_levels, total_cost=total_cost,
        cost_breakdown=(
            cost_breakdown if cost_breakdown is not None
            else tuple({} for _ in degrees)
        ),
    )


def a_cadence_policy(**overrides: object) -> CadencePolicy:
    """The canonical cadence policy with optional field overrides."""
    return dataclasses.replace(load_policy(CADENCE_POLICY_PATH), **overrides)


def a_cadence_template(
    *, name: str = "cadenza_semplice", metre: tuple[int, int] = (4, 4),
    **overrides: object,
) -> CadenceTemplate:
    """The named cadence template for `metre`, with optional field overrides."""
    return dataclasses.replace(
        load_cadence_template(CADENCE_TEMPLATES_PATH, name, metre), **overrides,
    )


def a_profile(
    *, instrument: str | None = None, style: str = HUMANISATION_DEFAULT_STYLE,
    **overrides: object,
) -> HumanisationProfile:
    """The merged instrument+style humanisation profile, with field overrides. `instrument` defaults to the
    default binding's first row profile (data/formations/_defaults.yaml): no instrument is named here (M011)."""
    chosen: str = load_default_profiles()[0] if instrument is None else instrument
    return dataclasses.replace(load_profile(chosen, style), **overrides)


def a_target(*, name: str = "pianoteq_harpsichord", **overrides: object) -> RenderTarget:
    """The named render target descriptor, with optional field overrides."""
    return dataclasses.replace(load_target(name), **overrides)


def a_geometry(
    *, strings: tuple[tuple[str, int], ...] | None = None, max_position: int = 7,
    finger_reach: tuple[int, ...] = (0, 1, 2, 3, 4),
    combinable: tuple[frozenset[str], ...] | None = None, max_gap: int = 1,
) -> StringGeometry:
    """A four-string violin-like stopping geometry."""
    return StringGeometry(
        strings=(
            strings if strings is not None
            else (("G", 55), ("D", 62), ("A", 69), ("E", 76))
        ),
        max_position=max_position, finger_reach=finger_reach,
        combinable=(
            combinable if combinable is not None else (
                frozenset({"G", "D"}), frozenset({"D", "A"}), frozenset({"A", "E"}),
            )
        ),
        max_gap=max_gap,
    )


def a_actuator(
    *, name: str = "rh", lo: int = 53, hi: int = 89, method: str = "span",
    max_simultaneous: int = 5, span: int | None = 12,
    geometry: StringGeometry | None = None, harmonics: frozenset[int] | None = None,
) -> ActuatorReach:
    """One keyboard-hand actuator (span method, five-note reach)."""
    return ActuatorReach(
        name=name, lo=lo, hi=hi, method=method, max_simultaneous=max_simultaneous,
        span=span, geometry=geometry, harmonics=harmonics,
    )


def a_reach(
    *, name: str = "test_keyboard", actuators: tuple[ActuatorReach, ...] | None = None,
) -> InstrumentReach:
    """A single-actuator instrument reach under a neutral test name (the name only labels messages)."""
    return InstrumentReach(
        name=name,
        actuators=actuators if actuators is not None else (a_actuator(),),
    )
