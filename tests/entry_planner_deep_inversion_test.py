"""Tests for the entry grid's role-inversion term (planner.entry_planner_crossing, #0358).

The entry grid searches `lead_drop in (0, 12, 5, 17)`, so it can seat the lead a whole octave down.
For a self-imitation DEVICE every term that could price that is switched off -- `voice_crossing` is
dropped from the entry tally (development entries are crossing-exempt at the final gate) and
`crossing`/`muddy` are zeroed for the device -- so an octave-dropped lead won whenever it shaved one
warning, and `invention C/1000` put the bass 15 semitones ABOVE the soprano through bars 27 and 33.

The threshold is a corpus measurement, not a taste: across Bach's fifteen two-part inventions
(BWV 772-786) the parts cross at 6 of 5795 shared attacks -- 0.1%, nine of them never -- and NEVER by
more than 4 semitones. So Bach scores 0 on this term by construction, which is what makes it safe to
rank above the (Bach-legal) warning count.
"""

from fractions import Fraction

from common.domain import Note
from planner.entry_planner_crossing import (
    DEEP_INVERSION_SEMITONES,
    crossing_vertical_count,
    deep_inversion_count,
)


def _pair(upper_pitch: int, lower_pitch: int) -> list[Note]:
    """One shared vertical: voice 0 (upper role) against voice 1 (lower role)."""
    return [
        Note(pitch=upper_pitch, onset=Fraction(0), duration=Fraction(1, 4), voice=0, degree=1),
        Note(pitch=lower_pitch, onset=Fraction(0), duration=Fraction(1, 4), voice=1, degree=1),
    ]


def check_the_threshold_is_bachs_measured_maximum() -> None:
    """4 semitones: the deepest crossing in any of the fifteen two-part inventions."""
    assert DEEP_INVERSION_SEMITONES == 4


def check_a_role_swap_is_counted() -> None:
    """#0358's repro shape: the bass a major tenth above the soprano."""
    notes = _pair(upper_pitch=48, lower_pitch=63)      # lower is 15 semitones above
    assert deep_inversion_count(notes=notes, lead_voice=0, cs_voice=1) == 1


def check_a_crossing_within_bachs_range_is_NOT_counted() -> None:
    """The must-reject: at Bach's own maximum depth the term must stay silent, or it would price
    the idiomatic brief crossing his inventions actually contain."""
    notes = _pair(upper_pitch=60, lower_pitch=64)      # lower is 4 semitones above -- Bach's max
    assert deep_inversion_count(notes=notes, lead_voice=0, cs_voice=1) == 0
    # ... while the older, width-blind term counts it, which is exactly why a second term was needed
    assert crossing_vertical_count(notes=notes, lead_voice=0, cs_voice=1) == 1


def check_one_semitone_past_bach_is_counted() -> None:
    """The boundary is the corpus maximum, so 5 semitones is past it."""
    notes = _pair(upper_pitch=60, lower_pitch=65)
    assert deep_inversion_count(notes=notes, lead_voice=0, cs_voice=1) == 1


def check_an_uncrossed_vertical_is_not_counted() -> None:
    """Normal spacing scores 0 however wide."""
    for lower in (24, 48, 59):
        notes = _pair(upper_pitch=60, lower_pitch=lower)
        assert deep_inversion_count(notes=notes, lead_voice=0, cs_voice=1) == 0, lower


def check_the_roles_come_from_voice_index_not_argument_order() -> None:
    """The upper role is the lower voice INDEX, whichever voice is leading the entry."""
    notes = _pair(upper_pitch=48, lower_pitch=63)
    assert deep_inversion_count(notes=notes, lead_voice=1, cs_voice=0) == 1
