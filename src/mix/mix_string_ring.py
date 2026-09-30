"""The ring of the string a bowed instrument's bow leaves, and the string set behind it.

A bowed note does not stop when the bow leaves it. The string goes on vibrating until the
hand takes it again, so a broken chord -- bowed UP across the strings -- leaves its bass note
sounding under the figure above. That ring is what makes one line on a cello read as two
voices, and without it an arpeggio is a chain of separate dabs (operator ear 2026-09-18).
It is the ring UNDER the line only: ringing every crossing, the upper strings' own tails sit
on top of the music and beat against it, which the same ear heard at once as mushy and
electronic (`playability_string_geometry.string_left_ringing` holds the reasons).

The one exception is a string NOTHING DAMPS (2026-09-29, the operator's queue of 2026-09-28): an
open string -- or any note of a fretted instrument -- rings whichever way the bow leaves it, when
the instrument's `open_strings` block is switched on (`mix.mix_open_strings`; switched on per
instrument once the operator has heard it -- the cello since 2026-09-30). Crossing up it rings at this ring; crossing
DOWN -- the rings the exception adds, over the line -- at the block's own `ring_either_way_fill`,
never longer (2026-09-30). The same block carries the sympathetic resonance of the strings nobody
bows, which the render adds on the voice's track.

The render says so with a played-length `fill` above 1 on a crossing
(`exordium_played_length._voice_fill`, render_mix.md section 5.1). The ring is the one fill the
performance's shaping never scales: it is the string's physics, not the bow. Which pairs cross is not a render
opinion: it is the instrument's own authored string set (`data/instruments/<name>.yaml`,
`reach.method: strings`), read here so the mix layer never re-declares an open-string map
that already exists (A007).
"""
from dataclasses import dataclass
from fractions import Fraction

from common.constants import INSTRUMENTS_DIR, MAX_FILL, SYMPATHETIC_STRING_SLOTS
from mix.mix_open_strings import RING_EVERY_NOTE, OpenStrings, SympatheticResonance
from playability.playability_reach_model import InstrumentReach
from playability.playability_schema_loader import load_instrument_reach
from playability.playability_string_geometry import (
    StringGeometry, string_left_ringing, string_left_ringing_either_way)

_STRINGS_METHOD: str = "strings"


@dataclass(frozen=True)
class StringRing:
    """One bowed instrument's ring: how long a note the bow crosses away from goes on
    sounding, the string set that decides which pairs are crossings, and its open-string
    block (None when the mix authors none)."""

    instrument: str
    fill: Fraction
    geometry: StringGeometry
    open_strings: OpenStrings | None

    def __post_init__(self) -> None:
        assert 1 < self.fill <= MAX_FILL, (
            f"instrument mix {self.instrument!r}: string_ring {self.fill} must be > 1 and "
            f"<= {MAX_FILL}. It is the ring of the string the bow just left, which by "
            f"definition sounds INTO the next note; at or below 1 the note stops at the "
            f"next onset and rings nothing"
        )
        assert self.open_strings is None or len(self.geometry.strings) <= SYMPATHETIC_STRING_SLOTS, (
            f"instrument mix {self.instrument!r}: open_strings needs at most "
            f"{SYMPATHETIC_STRING_SLOTS} strings (the resonator bank's), but the instrument has "
            f"{len(self.geometry.strings)}")
        assert self.open_strings is None or self.open_strings.ring_either_way_fill <= self.fill, (
            f"instrument mix {self.instrument!r}: open_strings ring_either_way_fill "
            f"{self.open_strings.ring_either_way_fill} exceeds string_ring {self.fill}. The ring either "
            f"way sounds OVER the line when the bow crosses down, so it never outlasts the ring under it")

    def _switched_on(self) -> OpenStrings | None:
        return self.open_strings if self.open_strings is not None and self.open_strings.enabled else None

    def fill_into(self, *, first: int, second: int, otherwise: Fraction) -> Fraction:
        """The played-length fill for a note at pitch *first* whose successor is *second*:
        this ring where the bow crosses UP and leaves that string sounding UNDER the line; with the
        open strings switched on, the block's `ring_either_way_fill` where it leaves a string
        nothing damps any other way (down); else *otherwise* (the note's own label fill)."""
        if string_left_ringing(first=first, second=second, geometry=self.geometry):
            return self.fill
        on: OpenStrings | None = self._switched_on()
        if on is not None and string_left_ringing_either_way(
                first, second, self.geometry, every_note=on.ring_either_way == RING_EVERY_NOTE):
            return on.ring_either_way_fill
        return otherwise

    def resonance(self) -> SympatheticResonance | None:
        """The sympathetic resonator bank the render adds on this instrument's track, or None
        when its open strings are not switched on."""
        on: OpenStrings | None = self._switched_on()
        return None if on is None else on.resonance


def build_string_ring(fill: Fraction | None, instrument: str,
                      open_strings: OpenStrings | None) -> StringRing | None:
    """The bowed ring *instrument*'s mix authors, or None when it authors no `string_ring`
    -- every plucked, struck and blown instrument, which ring nothing behind them. The
    string set comes from the instrument's own playability file; an instrument that
    declares none is refused rather than left silently ringing nothing, and so is an
    `open_strings` block with no ring to lengthen."""
    if fill is None:
        assert open_strings is None, (
            f"instrument mix {instrument!r} authors open_strings but no string_ring: the open "
            f"strings ring for the string's own length, so author string_ring too (or drop "
            f"open_strings -- a plucked, struck or blown instrument has neither)")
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
    return StringRing(instrument=instrument, fill=fill, geometry=geometries[0],
                      open_strings=open_strings)
