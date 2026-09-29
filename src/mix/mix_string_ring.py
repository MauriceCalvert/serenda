"""The ring of the string a bowed instrument's bow leaves, and the string set behind it.

A bowed note does not stop when the bow leaves it. The string goes on vibrating until the
hand takes it again, so a broken chord -- bowed UP across the strings -- leaves its bass note
sounding under the figure above. That ring is what makes one line on a cello read as two
voices, and without it an arpeggio is a chain of separate dabs (operator ear 2026-09-18).
It is the ring UNDER the line only: ringing every crossing, the upper strings' own tails sit
on top of the music and beat against it, which the same ear heard at once as mushy and
electronic (`playability_string_geometry.string_left_ringing` holds the reasons).

The render says so with a played-length `fill` above 1 on a crossing
(`exordium_played_length._voice_fill`, render_mix.md section 5.1). The ring is the one fill the
performance's shaping never scales: it is the string's physics, not the bow. Which pairs cross is not a render
opinion: it is the instrument's own authored string set (`data/instruments/<name>.yaml`,
`reach.method: strings`), read here so the mix layer never re-declares an open-string map
that already exists (A007).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants import INSTRUMENTS_DIR, MAX_FILL
from playability.playability_reach_model import InstrumentReach
from playability.playability_schema_loader import load_instrument_reach
from playability.playability_string_geometry import StringGeometry, string_left_ringing

_STRINGS_METHOD: str = "strings"


@dataclass(frozen=True)
class StringRing:
    """One bowed instrument's ring: how long a note the bow crosses away from goes on
    sounding, and the string set that decides which pairs are crossings."""

    instrument: str
    fill: Fraction
    geometry: StringGeometry

    def __post_init__(self) -> None:
        assert 1 < self.fill <= MAX_FILL, (
            f"instrument mix {self.instrument!r}: string_ring {self.fill} must be > 1 and "
            f"<= {MAX_FILL}. It is the ring of the string the bow just left, which by "
            f"definition sounds INTO the next note; at or below 1 the note stops at the "
            f"next onset and rings nothing"
        )

    def fill_into(self, *, first: int, second: int, otherwise: Fraction) -> Fraction:
        """The played-length fill for a note at pitch *first* whose successor is *second*:
        this ring where the bow crosses UP and leaves that string sounding UNDER the line,
        else *otherwise* (the note's own label fill). `string_left_ringing` owns the three
        cases that do not ring -- one string, a hand shift, and a crossing down."""
        if not string_left_ringing(first=first, second=second, geometry=self.geometry):
            return otherwise
        return self.fill


def build_string_ring(fill: Fraction | None, instrument: str) -> StringRing | None:
    """The bowed ring *instrument*'s mix authors, or None when it authors no `string_ring`
    -- every plucked, struck and blown instrument, which ring nothing behind them. The
    string set comes from the instrument's own playability file; an instrument that
    declares none is refused rather than left silently ringing nothing."""
    if fill is None:
        return None
    path = INSTRUMENTS_DIR / f"{instrument}.yaml"
    assert path.exists(), (
        f"instrument mix {instrument!r} authors a string_ring, but there is no instrument "
        f"file at {path} to read its strings from. A ring is a property of the strings: "
        f"either the mix stem must match an instrument that has them, or drop string_ring"
    )
    reach: InstrumentReach = load_instrument_reach(path)
    geometries: list[StringGeometry] = [
        actuator.geometry for actuator in reach.actuators
        if actuator.method == _STRINGS_METHOD and actuator.geometry is not None
    ]
    assert len(geometries) == 1, (
        f"instrument mix {instrument!r} authors a string_ring, but {path} declares "
        f"{len(geometries)} actuator(s) with `reach.method: {_STRINGS_METHOD}`; a ring needs "
        f"exactly one string set to decide which pairs cross"
    )
    return StringRing(instrument=instrument, fill=fill, geometry=geometries[0])
