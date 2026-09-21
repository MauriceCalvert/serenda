# Degree convention: 1-based. Duration convention: whole-note units.
"""The free tail's ENDPOINT is the pitch the next stamp opens that voice on (#0435).

Every episode ever planned carries `target_pitch_level=(0, 0)` -- "settle near the final
statement's own anchor" -- so the tail ended wherever its last repetition had opened and the
entry after it opened wherever the entry planner had seated it. Nothing joined the two, and
the continuing voice was teleported into the entry instead of led there. Bob, blind on
duetto G/1005: *"The engine relocates a voice to make room for an entry by leaping it there,
rather than leading it there over the preceding two beats."* Bach's own spine, over 296
lower-led development entries of BWV 772-786, is that the continuing voice STEPS in --
median 2 semitones, p90 7, an octave or more 3/296.

The rule under test: `_arrival_endpoint` returns the pitch level NEAREST that arrival in the
tail's own frame, together with the episode's planned band WIDENED to admit it; a voice the
next stamp does not sound keeps the planned endpoint and the unwidened band. The fixtures it
MUST reject are an arrival an octave away (which the old constant-zero endpoint answered with
0) and one outside the planned band (which the first build of this fix CLAMPED, and clamping
guarantees a leap at the joint however well the tail is directed -- it put a new -12 into
duetto G/1005 at bar 45 where master had none).
"""
from __future__ import annotations

from episode.render_free_tail_prep import _arrival_endpoint
from theory.harmony import MAJOR_SCALE_ST
from theory.harmony_scale import diatonic_pos_to_midi

# C major, so a diatonic position IS a white key and the fixtures read as pitches.
_ROOT_PC: int = 0
_OPEN_DEGREE: int = 3      # deliberately not 1: a frame bug that cancels at the tonic would pass
_OPEN_OCTAVE: int = 4
_BASE_POS: int = _OPEN_OCTAVE * 7 + (_OPEN_DEGREE - 1)
_WIDE: tuple[int, int] = (-20, 20)


def _endpoint(*, departure_midi: int | None, planned_pl: int = 0,
              band: tuple[int, int] = _WIDE) -> tuple[int, tuple[int, int]]:
    """The (endpoint pitch level, solve window) for one voice of the tail."""
    return _arrival_endpoint(
        departure_midi=departure_midi, opening_degree=_OPEN_DEGREE,
        opening_octave=_OPEN_OCTAVE, planned_pl=planned_pl,
        root_pc=_ROOT_PC, scale=MAJOR_SCALE_ST, band=band,
    )


def _target(*, departure_midi: int | None, planned_pl: int = 0,
            band: tuple[int, int] = _WIDE) -> int:
    """Just the endpoint pitch level."""
    return _endpoint(
        departure_midi=departure_midi, planned_pl=planned_pl, band=band)[0]


def _realised(pl: int) -> int:
    """The MIDI the endpoint pitch level sounds, read in the tail's own frame."""
    return diatonic_pos_to_midi(
        pos=_BASE_POS + pl, root_pc=_ROOT_PC, scale=MAJOR_SCALE_ST,
    )


def check_the_endpoint_sounds_the_pitch_the_next_stamp_opens_on() -> None:
    """The whole point: hand the tail an arrival and its endpoint realises that pitch, so
    the seam into the entry is zero and the voice is already in position."""
    for departure in (60, 64, 67, 72, 76):
        assert _realised(_target(departure_midi=departure)) == departure, (
            f"the tail's endpoint must sound the arrival {departure}, not its own anchor")


def check_an_arrival_an_octave_away_moves_the_endpoint_a_full_octave() -> None:
    """The fixture the old constant endpoint MUST fail. Frame pl 0 realises E5 (the
    repetition's own anchor); an entry opening an octave below needs pl -7, and answering
    it with 0 is the twelve-semitone teleport #0435 measured at 10 of 85 lower-led
    development entries against Bach's 3 of 296."""
    anchor: int = _realised(0)
    below: int = anchor - 12
    pl: int = _target(departure_midi=below)
    assert pl == -7, f"an octave below the anchor is pl -7 in this frame, got {pl}"
    assert _realised(pl) == below, "and it must realise that pitch exactly"


def check_an_arrival_off_the_scale_takes_the_nearest_level() -> None:
    """An entry in a foreign key opens on a pitch the tail's frame has no level for. The
    endpoint is the NEAREST level -- a semitone out at worst, which is inside the step Bach
    walks -- never a refusal and never the anchor."""
    anchor: int = _realised(0)
    pl: int = _target(departure_midi=anchor + 1)
    assert abs(_realised(pl) - (anchor + 1)) <= 1, (
        "a chromatic arrival must be answered by the nearest diatonic level")
    assert pl != 0 or _realised(0) == anchor, "and the frame must still read as itself"


def check_an_arrival_outside_the_planned_band_widens_the_window() -> None:
    """The fixture that must reject a CLAMPED endpoint. Where the entry is seated outside
    the episode's own planned band -- duetto G/1005's peroration stretto opens the upper
    voice a seventh below its episode's floor -- clamping the endpoint into the band
    guarantees a leap at the joint however well the tail is directed. The band gives way
    (it is a soft planning hint, L003); the window widens exactly as far as the arrival and
    no further, in the one direction the arrival lies."""
    above: int = _realised(4)
    pl, (lo, hi) = _endpoint(departure_midi=above, band=(-3, 2))
    assert pl == 4, f"the endpoint must still be the arrival, got {pl}"
    assert (lo, hi) == (-3, 4), (
        f"the window must widen up to the arrival and keep its floor, got {(lo, hi)}")
    below: int = _realised(-6)
    pl, (lo, hi) = _endpoint(departure_midi=below, band=(-3, 2))
    assert pl == -6 and (lo, hi) == (-6, 2), (
        f"and downward the same, got {pl} in {(lo, hi)}")


def check_an_arrival_inside_the_band_leaves_the_window_alone() -> None:
    """The window is widened, never loosened for its own sake: an arrival the band already
    contains changes nothing about it."""
    inside: int = _realised(1)
    pl, band = _endpoint(departure_midi=inside, band=(-3, 2))
    assert pl == 1 and band == (-3, 2), (
        f"an arrival inside the band must leave it untouched, got {pl} in {band}")


def check_a_voice_the_next_stamp_does_not_sound_keeps_the_planned_endpoint() -> None:
    """No arrival is the ABSENCE of a target, not a softened one: the two halves of a
    journey-split gap, and a voice silent in the next stamp, keep the planned endpoint --
    the final statement's own anchor, which is what every episode did before #0435."""
    assert _endpoint(departure_midi=None, band=(-3, 2)) == (0, (-3, 2)), (
        "no arrival must leave the planned endpoint and the band untouched")
    assert _target(departure_midi=None, planned_pl=-2) == -2, (
        "including a planned endpoint that is not zero")
