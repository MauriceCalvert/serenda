# Duration convention: whole-note units.

"""The canon rhythm mine's data types (spec S0.3).

`VoiceRhythm` is ONE actuator of one movement, measured; `RoleTable` is a metre class's pooled
table for one role (the canonic pair, or the free bass). Both are frozen and hold only plain
values, so the pure mine (`extract_canon_rhythm`, `extract_canon_rhythm_table`) never sees the
corpus and the emitter never sees a database row.
"""

from dataclasses import dataclass
from fractions import Fraction


@dataclass(frozen=True)
class VoiceRhythm:
    """One actuator's rhythm in one movement. `windows` is one `(has_minim, has_quarter,
    has_rest)` triple per sliding 2-bar window; `rests` holds only the gaps that count."""

    movement: int
    ordinal: int
    role: str                                       # "canonic" | "bass"
    metre_class: str
    iois: tuple[Fraction, ...]
    rests: tuple[Fraction, ...]
    windows: tuple[tuple[bool, bool, bool], ...]
    longest_ioi: Fraction
    rest_share: float


@dataclass(frozen=True)
class RoleTable:
    """One (metre class, role) table. `movements` below the mine's floor makes it
    `insufficient_n` at emit and no consumer may draw from it (L021)."""

    role: str
    movements: int
    voices: int
    value_share: dict[Fraction, float]
    long_value_share: dict[Fraction, float]
    long_unlisted: int
    rest_time_share: tuple[float, float, float]           # median_low, p10, p90
    rest_per_voice: tuple[tuple[int, int, float], ...]    # (movement, ordinal, share)
    rest_length_share: dict[Fraction, float]
    two_bar_window: tuple[float, float, float]            # with_minim, with_quarter, with_rest
    longest_ioi_per_voice: tuple[tuple[int, int, Fraction], ...]
