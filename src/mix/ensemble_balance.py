"""Ensemble balance: the dynamic part of an ensemble (render_mix spec section 2)
-- the lead/duck treatments and the ``ramp_ms`` of the lead<->duck level handoff
(section 4.3), plus the builder that parses the descriptor ``balance:`` mapping.

Split out of ``mix.ensemble`` (M008): these are the treatment dataclasses and
their validation; ``mix.ensemble`` re-exports them so the public API is unchanged.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from common.constants import (
    DUCK_DB_MIN,
    LEAD_DB_MAX,
    MAX_RAMP_MS,
    MAX_TRIM,
)
from mix.instrument_mix import (
    ArticFill,
    InstrumentMix,
    fraction_field,
    parse_artic_fills,
)


@dataclass(frozen=True)
class LeadTreatment:
    """The foreground voice's treatment in a span (spec section 2): it sits at
    ``level_db`` (>= 0; a small lift is allowed) and plays its instrument's
    articulation at face value."""

    level_db: float

    def __post_init__(self) -> None:
        assert isinstance(self.level_db, (int, float)) and not isinstance(
            self.level_db, bool
        ), f"lead.level_db must be a number, got {self.level_db!r}"
        assert 0.0 <= self.level_db <= LEAD_DB_MAX, (
            f"lead.level_db {self.level_db} is outside [0, {LEAD_DB_MAX}]"
        )


@dataclass(frozen=True)
class DuckTreatment:
    """Every non-leading voice's treatment in a span (spec section 2). The three
    attenuators are disentangled (the ownership rule, section 4.4): ``level_db``
    OWNS the balance (the whole loudness relief), ``velocity_trim`` is attack
    bite only, and the dynamic CC1 shape is never touched. ``articulation`` +
    ``default_fill`` REPLACE the instrument's table for a ducked note (the duck
    cushions: more legato, gentler staccato), per the design section 4 example."""

    level_db: float
    velocity_trim: int = 0
    articulation_override: dict[str, ArticFill] | None = None
    default_fill_override: Fraction | None = None

    def __post_init__(self) -> None:
        assert isinstance(self.level_db, (int, float)) and not isinstance(
            self.level_db, bool
        ), f"duck.level_db must be a number, got {self.level_db!r}"
        assert DUCK_DB_MIN <= self.level_db <= 0.0, (
            f"duck.level_db {self.level_db} is outside [{DUCK_DB_MIN}, 0] -- it "
            f"pulls the voice DOWN in the mix (a positive value would push it up, "
            f"which is the lead's job)"
        )
        assert isinstance(self.velocity_trim, int) and not isinstance(
            self.velocity_trim, bool
        ), f"duck.velocity_trim must be an int, got {self.velocity_trim!r}"
        assert 0 <= self.velocity_trim <= MAX_TRIM, (
            f"duck.velocity_trim {self.velocity_trim} is outside [0, {MAX_TRIM}]"
        )
        assert self.default_fill_override is None or (
            isinstance(self.default_fill_override, Fraction)
            and self.default_fill_override > 0
        ), (
            f"duck.default_fill_override {self.default_fill_override} must be a "
            f"Fraction > 0 or None"
        )

    def fill_for(self, label: str | None, instrument: InstrumentMix) -> Fraction:
        """A ducked note's played-length fill: the duck's ``articulation_override``
        entry, else its ``default_fill_override``, else the instrument's own
        default (the duck table REPLACES the instrument's by_label -- the
        cushioning character is the ensemble's, design section 4)."""
        table: dict[str, ArticFill] = self.articulation_override or {}
        entry: ArticFill | None = table.get(label) if label else None
        if entry is not None:
            return entry.fill
        if self.default_fill_override is not None:
            return self.default_fill_override
        return instrument.default_fill


@dataclass(frozen=True)
class Balance:
    """The dynamic part of the ensemble (spec section 2): the lead/duck treatments
    and the ``ramp_ms`` of the lead<->duck level handoff (section 4.3)."""

    ramp_ms: float
    lead: LeadTreatment
    duck: DuckTreatment

    def __post_init__(self) -> None:
        assert isinstance(self.ramp_ms, (int, float)) and not isinstance(
            self.ramp_ms, bool
        ), f"balance.ramp_ms must be a number, got {self.ramp_ms!r}"
        assert 0.0 <= self.ramp_ms <= MAX_RAMP_MS, (
            f"balance.ramp_ms {self.ramp_ms} is outside [0, {MAX_RAMP_MS}]"
        )


def _build_balance(raw: Any, name: str) -> Balance:
    assert isinstance(raw, dict), (
        f"ensemble {name!r}: 'balance' must be a mapping, got {type(raw).__name__}"
    )
    lead_raw: Any = raw.get("lead", {})
    duck_raw: Any = raw.get("duck", {})
    assert isinstance(lead_raw, dict) and isinstance(duck_raw, dict), (
        f"ensemble {name!r}: balance.lead and balance.duck must be mappings"
    )
    duck_default: Any = duck_raw.get("default_fill")
    duck_artic: dict[str, ArticFill] = parse_artic_fills(
        duck_raw.get("articulation", {}), f"ensemble {name!r} balance.duck.articulation")
    return Balance(
        ramp_ms=float(raw.get("ramp_ms", 0.0)),
        lead=LeadTreatment(level_db=float(lead_raw.get("level_db", 0.0))),
        duck=DuckTreatment(
            level_db=float(duck_raw.get("level_db", 0.0)),
            velocity_trim=int(duck_raw.get("velocity_trim", 0)),
            articulation_override=duck_artic or None,
            default_fill_override=(
                None if duck_default is None
                else fraction_field(
                    duck_default, f"ensemble {name!r} balance.duck.default_fill")
            ),
        ),
    )
