"""#0426: an episode rep realises its line in the octave its BOUNDS were measured in.

`render_grids_register._pl_range_and_octave` returns (pl_lo, pl_hi, octave) and its own docstring
says a caller that realises pitches from those bounds must anchor on that octave. The planner's
`opening_octave` was assigned for the voice's UNTRANSPOSED line, so a rep that hands a line to the
other voice -- an exchange rep, or a dominant-prep rep whose roles swap so the pedal rides the bass
-- can be given an opening degree whose pitch at the planned octave falls outside the band, and the
function re-anchors. A wrapper used to DISCARD the octave, and the rep slice realised from the
planner's, an octave from the frame the bounds describe. That wrapper is gone (#0435 found the
free tail making the identical mistake at its last call site), so the octave can no longer be
dropped by accident -- but the invariant below is the rep slice's own and stands whatever the
helper is called.

The reject fixture below is that exact shape: it FAILS on the discarded-octave usage, because the
planner's octave puts the line outside the band the bounds were computed for.
"""
from __future__ import annotations

from dataclasses import dataclass

from episode.render_grids_register import _pl_range_and_octave
from theory.harmony import MAJOR_SCALE_ST, MINOR_SCALE_ST, diatonic_pos_to_midi, parse_key

_KEY: str = "C"
# A soprano band an octave above where the planner anchored this voice: the shape a swapped rep
# produces, since the planner chose octave 4 for the OTHER line's opening degree.
_BAND: tuple[int, int] = (61, 75)
_INSTRUMENT: tuple[int, int] = (53, 89)
_PLANNED_OCTAVE: int = 4
_DEGREE: int = 1                      # C: C4 = 60, one semitone under the band floor


@dataclass(frozen=True)
class _Spec:
    """The two fields `_pl_range_and_octave` reads off an EpisodeSpec."""
    register: dict[int, tuple[int, int]]
    opening_octave: dict[int, int]


def _midi_at(octave: int, degree: int, pl: int = 0) -> int:
    root_pc, mode = parse_key(key=_KEY)
    scale = MAJOR_SCALE_ST if mode == "major" else MINOR_SCALE_ST
    return diatonic_pos_to_midi(pos=octave * 7 + (degree - 1) + pl, root_pc=root_pc, scale=scale)


def _bounds() -> tuple[int, int, int]:
    spec = _Spec(register={0: _BAND}, opening_octave={0: _PLANNED_OCTAVE})
    return _pl_range_and_octave(
        spec=spec, voice=0, opening_degree=_DEGREE, key=_KEY, instrument_range=_INSTRUMENT,
    )


def check_the_planned_octave_is_outside_the_band() -> None:
    """The premise: the fixture really is a swapped rep's shape, not a no-op."""
    assert not _BAND[0] <= _midi_at(_PLANNED_OCTAVE, _DEGREE) <= _BAND[1], (
        "the fixture must put the planner's anchor outside the band, or it tests nothing")


def check_the_returned_octave_lands_in_the_band() -> None:
    """The re-anchoring fires and picks an octave whose pl-zero sounds inside the band."""
    _lo, _hi, octave = _bounds()
    assert octave != _PLANNED_OCTAVE, "the re-anchoring must fire on this fixture"
    assert _BAND[0] <= _midi_at(octave, _DEGREE) <= _BAND[1]


def check_the_bounds_are_relative_to_the_returned_octave() -> None:
    """THE REJECT FIXTURE. Realised from the RETURNED octave the bounds stay inside the band;
    realised from the PLANNER's -- what the rep slice did before #0426 -- they do not. Both ends
    are asserted, so a fix that merely shifted the bounds would fail too."""
    pl_lo, pl_hi, octave = _bounds()
    for pl in (pl_lo, pl_hi):
        assert _BAND[0] <= _midi_at(octave, _DEGREE, pl) <= _BAND[1], (
            f"pl {pl} leaves the band when anchored on the octave its bounds were measured in")
    outside = [pl for pl in (pl_lo, pl_hi)
               if not _BAND[0] <= _midi_at(_PLANNED_OCTAVE, _DEGREE, pl) <= _BAND[1]]
    assert outside, (
        "anchoring on the planner's octave must put the bounds outside the band -- otherwise this "
        "fixture cannot reject the pre-#0426 behaviour")
