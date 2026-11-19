"""The resolver's tag vocabulary (notation_output.md S3.1).

One `LayoutTag` per `NotatedNote`, positional; both backends consume the
identical stream and differ only in serialisation. `beam_positions` (a
quantised between-staves beam height pair, staff spaces) is carried on
cross-staff groups only -- LilyPond sets those by hand (S9); everywhere else
the engine's optical defaults are the better engraver.
"""

from dataclasses import dataclass, field
from fractions import Fraction

from common.constants import (
    MIDDLE_C,
    NOTATION_LEDGER_LIMIT,
    NOTATION_MIN_DWELL,
    NOTATION_SLOPE_QUANTUM,
    NOTATION_SPLIT_HYSTERESIS,
)


@dataclass(frozen=True)
class BeamLevel:
    level: int   # 1 = eighth (primary), 2 = sixteenth, 3 = thirty-second, 4 = sixty-fourth
    role:  str   # "begin" | "continue" | "end" | "forward-hook" | "backward-hook"


@dataclass(frozen=True)
class StaffAssignment:
    staff_index:  list[int]         # 1 upper / 2 lower (1 for one_per_voice)
    clef:         list[str]         # clef in force at each note
    clef_here:    list[str | None]  # printed clef change AT this note
    voice_number: list[int]         # the ONE numbering scheme (S3.3)
    homes:        dict[int, int]    # voice -> home staff, EVERY voice of the stream (a rest-only voice
                                    # the staff its body seats it on, output.part_staff; S1.0 C23)


@dataclass(frozen=True)
class LayoutTag:
    staff_index:    int                    # 1 upper / 2 lower
    stem:           str                    # "up" | "down" | "none"
    voice_number:   int                    # 1..4, keyboard convention (S3.3)
    beam_group:     int | None
    beam_levels:    tuple[BeamLevel, ...]  # per-level state (S3.6); () unbeamed
    cross_staff:    bool
    clef_here:      str | None             # printed clef change AT this note
    accidental:     str | None             # glyph, A5 the sole authority
    courtesy:       bool                   # glyph is cautionary/parenthesised
    chord_head:     bool
    chord_member:   bool
    beam_positions: tuple[Fraction, Fraction] | None = None


@dataclass(frozen=True)
class LayoutConfig:
    policy:        str       # NOTATION_POLICY_* : grand_staff | one_per_voice | single_staff (S3.2)
    split_point:   int = MIDDLE_C
    hysteresis:    int = NOTATION_SPLIT_HYSTERESIS
    min_dwell:     Fraction = field(default_factory=lambda: NOTATION_MIN_DWELL)
    ledger_limit:  int = NOTATION_LEDGER_LIMIT
    # L027: engraved output carries NO cautionary/courtesy accidentals (operator
    # ruling 2026-07-10). Off by default; the courtesy sub-pass survives only as
    # the layout-check's reject fixture (the thing the law forbids).
    courtesy_on:   bool = False
    slope_quantum: Fraction = field(default_factory=lambda: NOTATION_SLOPE_QUANTUM)


@dataclass(frozen=True)
class ResolvedLayout:
    """The resolver's output (S3.1): one tag per note, positional, and each voice's HOME staff as A1 decided it
    -- the one statement of home the writers read (the Voice's host staff, the annotation's staff), never
    re-derived from the tags (S1.0 C23)."""
    tags:  tuple[LayoutTag, ...]
    homes: dict[int, int]
