"""The free bass on the piece's OWN harmonic grid (spec S3.4): what it anchors to, what it is
pulled toward, and the spelling channel its accidentals sound through.

The bass used to realise every note straight through a diatonic position map, so its chromatic
content was a structural zero however the plan travelled: there was no channel. It also aimed at
chord tones read from `chord_degrees_in_frame`, which admits a natural a semitone BELOW a chord pc
unconditionally -- so degree 7 counted as a chord tone of a plain tonic, and a target and a
realisation could disagree. Both are fixed here, and both are falsified below.
"""

from fractions import Fraction

import pytest

from canon.canon_bass_plan import _root_pos, mixed_grid, slot_root_degree
from common.domain import HarmonicGrid, HarmonicSlot
from register.skeleton import key_pos_midi
from theory.grid_harmony import chord_degrees_in_frame, spell_line
from weave.weave_line import WeaveLine

_Q = Fraction(1, 4)
_BAR = Fraction(1)
_SUBJECT = WeaveLine(degrees=(1, 2, 3, 1), durations=(_Q,) * 4, pitch_levels=(0, 1, 2, 0), name="S")
# A wide keyboard-bass compass, so a seat is decided by the anchor rather than by the edges.
_BAND = (36, 72)


def _slot(start: Fraction, *, root_pc: int, chord: set[int], numeral: str = "I",
          function: str = "T", raised: set[int] | None = None) -> HarmonicSlot:
    return HarmonicSlot(start=start, end=start + _BAR, local_key="C", function=function,
                        numeral=numeral, root_pc=root_pc, chord_pcs=frozenset(chord),
                        raised_natural_pcs=frozenset(raised or set()), is_dominant_prep=False)


def _tonic(start: Fraction) -> HarmonicSlot:
    return _slot(start, root_pc=0, chord={0, 4, 7})


def _applied_dominant(start: Fraction) -> HarmonicSlot:
    """V/V in C: a D major triad, so F is RAISED -- the declaration the bass spells against."""
    return _slot(start, root_pc=2, chord={2, 6, 9}, numeral="V/V", function="D", raised={5})


def _grid(slots) -> HarmonicGrid:
    return HarmonicGrid(slots=tuple(slots))


# ---- the chord-tone target ---------------------------------------------------------------------

def check_declared_only_stops_a_plain_tonic_admitting_its_leading_tone() -> None:
    """`{1, 3, 5}` is what a C major triad contains. Degree 7 (B) is a semitone below C, which the
    permissive reading admits -- and which as a TARGET pulls the bass onto a leading tone under a
    chord that has none (brief section 4.9)."""
    slot = _tonic(Fraction(0))
    assert chord_degrees_in_frame(slot=slot, frame_key="C") == frozenset({1, 3, 5, 7})
    assert chord_degrees_in_frame(slot=slot, frame_key="C",
                                  declared_only=True) == frozenset({1, 3, 5})


def check_declared_only_still_admits_a_raise_the_slot_declares() -> None:
    """Under V/V the F sharp IS the chord, and degree 4 is how the solver names it -- that reading
    must survive, or a declared raise becomes unreachable."""
    slot = _applied_dominant(Fraction(0))
    assert 4 in chord_degrees_in_frame(slot=slot, frame_key="C", declared_only=True)


# ---- the spelling channel ----------------------------------------------------------------------

def check_a_bass_note_on_a_declared_raise_sounds_it() -> None:
    """The channel Stage B opened: F under a declared raise is spelled F sharp. Without
    `spell_line` the note is diatonic whatever the grid says, which is why the bass read 0.000
    chromatic pcs. (The minor-key dominant's leading tone is the raise the home-key grid declares.)"""
    grid = _grid([_applied_dominant(Fraction(0)), _tonic(_BAR)])
    pm = key_pos_midi("C")
    f_natural = pm(3)                                     # degree 4 of C
    assert spell_line(midis=[f_natural], onsets=[Fraction(0)], grid=grid) == [f_natural + 1]


def check_the_same_note_under_an_undeclared_slot_is_not_raised() -> None:
    grid = _grid([_tonic(Fraction(0)), _tonic(_BAR)])
    pm = key_pos_midi("C")
    f_natural = pm(3)
    assert spell_line(midis=[f_natural], onsets=[Fraction(0)], grid=grid) == [f_natural]


# ---- the motivic anchor ------------------------------------------------------------------------

def check_the_statement_anchors_to_the_grid_s_own_root() -> None:
    grid = _grid([_tonic(Fraction(0)),
                  _slot(_BAR, root_pc=7, chord={7, 11, 2}, numeral="V", function="D")])
    assert slot_root_degree(grid=grid, key="C", onset=Fraction(0)) == 1
    assert slot_root_degree(grid=grid, key="C", onset=_BAR) == 5


def check_a_root_outside_the_key_refuses_rather_than_rounding() -> None:
    grid = _grid([_slot(Fraction(0), root_pc=1, chord={1, 5, 8})])
    with pytest.raises(AssertionError, match="not a natural degree"):
        slot_root_degree(grid=grid, key="C", onset=Fraction(0))


def check_the_mixed_grid_still_alternates_statement_and_run() -> None:
    """The alternating texture the operator approved is untouched by the change of anchor."""
    grid = _grid([_tonic(Fraction(i)) for i in range(8)])
    onsets, durs, figs = mixed_grid(
        subject=_SUBJECT, grid=grid, key="C", span_start=Fraction(0), body_end=Fraction(8),
        bar_length=_BAR, bass_base0=14, pm=key_pos_midi("C"), seed=1000, band=_BAND)
    assert len(onsets) == len(durs) == len(figs)
    assert any(f is not None for f in figs), "no motivic statement in the alternating grid"
    assert any(f is None for f in figs), "no free running span in the alternating grid"
    assert durs[:4] == [_Q] * 4                 # the first unit is the subject's own rhythm
    assert figs[0] == 0                         # the statement opens on the slot's root


def check_the_mixed_grid_stays_within_the_body() -> None:
    grid = _grid([_tonic(Fraction(i)) for i in range(6)])
    onsets, durs, _ = mixed_grid(
        subject=_SUBJECT, grid=grid, key="C", span_start=Fraction(2), body_end=Fraction(6),
        bar_length=_BAR, bass_base0=14, pm=key_pos_midi("C"), seed=42, band=_BAND)
    assert onsets[0] == Fraction(2)
    assert all(o + d <= Fraction(6) for o, d in zip(onsets, durs)), "a bass note ran past the body"


# ---- the statement seat -----------------------------------------------------------------------

def check_a_statement_seats_nearest_the_anchor() -> None:
    """Every statement's root sits in the octave nearest the bass's one anchor -- the seat the
    solve's own range is framed on (canon_breathing_solution.md Stops 3 and 4)."""
    pm = key_pos_midi("C")
    assert _root_pos(pm=pm, degree=1, near_midi=pm(14), band=_BAND) == 14
    assert _root_pos(pm=pm, degree=5, near_midi=pm(14), band=_BAND) in (11, 18)


def check_a_seat_never_leaves_the_basss_own_compass() -> None:
    """A root seated outside the compass is a target the solver can never reach, so the octaves are
    restricted to the playable ones rather than clamped afterwards."""
    pm = key_pos_midi("C")
    narrow = (48, 59)                                   # one octave of room
    for degree in range(1, 8):
        pos = _root_pos(pm=pm, degree=degree, near_midi=12, band=narrow)
        assert narrow[0] <= pm(pos) <= narrow[1], (
            f"degree {degree} seated at midi {pm(pos)}, outside {narrow}")


def check_a_degree_that_cannot_sound_in_the_compass_refuses() -> None:
    """The rejection fixture (E007): a band too narrow to hold the degree at all is a scoring fault,
    and it says so rather than seating the nearest playable thing."""
    with pytest.raises(AssertionError, match="sounds nowhere inside"):
        _root_pos(pm=key_pos_midi("C"), degree=2, near_midi=60, band=(60, 60))
