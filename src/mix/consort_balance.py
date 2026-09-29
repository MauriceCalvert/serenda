"""Consort balance: the dynamic part of an consort (render_mix spec section 2)
-- the lead/duck treatments and the ``ramp_ms`` of the lead<->duck level handoff
(section 4.3), plus the builder that parses the descriptor ``balance:`` mapping.

Split out of ``mix.consort`` (M008): these are the treatment dataclasses and
their validation; ``mix.consort`` re-exports them so the public API is unchanged.
"""
from dataclasses import dataclass
from fractions import Fraction
from typing import Any

from common.constants import (
    LEAD_DB_MAX,
    MAX_RAMP_MS,
    MAX_TRIM,
)
from mix.balance_house import assert_duck_depth
from mix.instrument_mix import (
    ArticFill,
    InstrumentMix,
    assert_fill,
    fill_field,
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
    attenuators are disentangled (the ownership rule, section 4.4): ``depth_db``
    OWNS the balance (the whole loudness relief), ``velocity_trim`` is attack
    bite only, and the dynamic CC1 shape is never touched. ``articulation`` +
    ``default_fill`` REPLACE the instrument's table for a ducked note (the duck
    cushions: more legato, gentler staccato), per the design section 4 example.

    ``depth_db`` is how far BELOW THE LEADING VOICE a following voice sits, positive
    (section 4.3) -- a CONTRAST, never a subtraction from the voice's own seat, so one
    number means one audible depth however each voice is seated. ``None`` authors none:
    the voice's own, or the instrument's, or the house depth applies
    (``mix.balance_house.duck_depth_for``). It replaced an absolute ``level_db`` on
    2026-09-18, which double-counted the seat: a seated hand ducked to seat + level."""

    depth_db: float | None = None
    velocity_trim: int = 0
    articulation_override: dict[str, ArticFill] | None = None
    default_fill_override: Fraction | None = None

    def __post_init__(self) -> None:
        if self.depth_db is not None:
            assert_duck_depth(self.depth_db, "balance.duck.depth_db")
        assert isinstance(self.velocity_trim, int) and not isinstance(
            self.velocity_trim, bool
        ), f"duck.velocity_trim must be an int, got {self.velocity_trim!r}"
        assert 0 <= self.velocity_trim <= MAX_TRIM, (
            f"duck.velocity_trim {self.velocity_trim} is outside [0, {MAX_TRIM}]"
        )
        if self.default_fill_override is None:
            return
        assert_fill(self.default_fill_override, "duck.default_fill_override")

    def fill_for(self, label: str, instrument: InstrumentMix) -> Fraction:
        """A ducked note's authored played-length fill: the duck's ``articulation_override``
        entry, else its ``default_fill_override``, else the instrument's own
        default (the duck table REPLACES the instrument's by_label -- the
        cushioning character is the consort's, design section 4). The performance's
        shaping scales it like any fill at or below 1 (``exordium_played_length``)."""
        table: dict[str, ArticFill] = self.articulation_override or {}
        entry: ArticFill | None = table.get(label)
        if entry is not None:
            return entry.fill
        if self.default_fill_override is not None:
            return self.default_fill_override
        return instrument.default_fill


@dataclass(frozen=True)
class Balance:
    """The dynamic part of the consort (spec section 2): the lead/duck treatments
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


def _depth_field(duck_raw: dict, name: str) -> float | None:
    """The consort-level duck depth, or None when it authors none (the instrument's or
    the house depth then applies). An absolute ``level_db`` is REFUSED by name: it was
    the pre-2026-09-18 key and means the opposite sign against a different reference."""
    assert "level_db" not in duck_raw, (
        f"consort {name!r}: balance.duck authors `level_db`, retired 2026-09-18. The duck is a "
        f"DEPTH below the leading voice, not an absolute level added to the voice's seat: write "
        f"`depth_db: 3.0` for 3 dB under the leader, or delete the key for the house depth "
        f"(data/humanisation/balance.yaml; render_mix.md section 4.3)")
    raw: Any = duck_raw.get("depth_db")
    return None if raw is None else float(raw)


def _build_balance(raw: Any, name: str) -> Balance:
    assert isinstance(raw, dict), (
        f"consort {name!r}: 'balance' must be a mapping, got {type(raw).__name__}"
    )
    lead_raw: Any = raw.get("lead", {})
    duck_raw: Any = raw.get("duck", {})
    assert isinstance(lead_raw, dict) and isinstance(duck_raw, dict), (
        f"consort {name!r}: balance.lead and balance.duck must be mappings"
    )
    duck_default: Any = duck_raw.get("default_fill")
    duck_artic: dict[str, ArticFill] = parse_artic_fills(
        duck_raw.get("articulation", {}), f"consort {name!r} balance.duck.articulation")
    return Balance(
        ramp_ms=float(raw.get("ramp_ms", 0.0)),
        lead=LeadTreatment(level_db=float(lead_raw.get("level_db", 0.0))),
        duck=DuckTreatment(
            depth_db=_depth_field(duck_raw, name),
            velocity_trim=int(duck_raw.get("velocity_trim", 0)),
            articulation_override=duck_artic or None,
            default_fill_override=(
                None if duck_default is None
                else fill_field(
                    duck_default, f"consort {name!r} balance.duck.default_fill")
            ),
        ),
    )
