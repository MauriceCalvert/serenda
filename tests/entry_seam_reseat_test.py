"""The development-entry seam reseat (imitative render_body) + the shared
seam_octave_shift primitive.

#0150 reseats the final CADENCE against its realised predecessor; the interior
DEVELOPMENT entry was never reseated, so a high-register or stretto entry could
land beyond the actuator's physical leap ceiling above a low CS/episode tail. The
enumerate-and-rank subject selection (a stretto genre ships a strettoable, often
high, subject) surfaced this on `fughetta --home-key C --seed 42` (a 27- and a
25-semitone entry leap). `_reseat_entry_to_predecessor` closes it, reusing the
shared whole-octave `seam_octave_shift` (which #0150's cadence reseat also uses).
"""
from fractions import Fraction
from types import SimpleNamespace

from driver import compose
from planner.entry_planner_octaves import seam_octave_shift
from composition_model.imitative import _last_pitch_per_voice_before


# ---------------------------------------------------------------------------
# seam_octave_shift: the pure whole-octave seam-reachability primitive.
# ---------------------------------------------------------------------------

def check_shift_zero_when_reachable() -> None:
    """A line whose opening is already within max_leap of the predecessor is not
    shifted."""
    assert seam_octave_shift(
        pitches=[72, 74, 76], prev_pitch=69, max_leap=24, compass=(48, 84),
    ) == 0


def check_shift_brings_opening_within_ceiling() -> None:
    """A 27-semitone entrance (84 over 57) exceeds the 24 ceiling; the minimal
    whole-octave shift is -1 (down 12), landing 72 within 15 of 57 and in compass
    -- the seed-42 fughetta bar-5 seam."""
    k: int = seam_octave_shift(
        pitches=[84, 79, 76], prev_pitch=57, max_leap=24, compass=(48, 89),
    )
    assert k == -1, k
    assert abs((84 + 12 * k) - 57) <= 24


def check_shift_zero_when_no_octave_fits_compass() -> None:
    """When every reachable shift would push a note out of compass, no shift is
    made (0) -- the checker still reports the genuine conflict (never a fabricated
    placement)."""
    # prev far below; the line can only reach it by dropping below the compass floor.
    assert seam_octave_shift(
        pitches=[84, 83], prev_pitch=20, max_leap=6, compass=(80, 96),
    ) == 0


def check_shift_prefers_smaller_octave_move() -> None:
    """Ties on reachability break to the smaller |shift| (minimal displacement)."""
    # 96 over 60 = 36 > ceiling 24; -1 -> 84 (gap 24, ok) beats -2 -> 72 (gap 12).
    k: int = seam_octave_shift(
        pitches=[96], prev_pitch=60, max_leap=24, compass=(48, 96),
    )
    assert k == -1, k


# ---------------------------------------------------------------------------
# _last_pitch_per_voice_before: the predecessor a re-entering line leaps from.
# ---------------------------------------------------------------------------

def _note(onset: str, pitch: int, voice: int):
    return SimpleNamespace(onset=Fraction(onset), pitch=pitch, voice=voice)


def check_last_pitch_per_voice_before_takes_most_recent() -> None:
    notes = [
        _note("0", 60, 0), _note("1/2", 64, 0), _note("0", 48, 1),
        _note("3/4", 55, 1), _note("2", 72, 0),  # onset 2 is AT/after boundary
    ]
    prev = _last_pitch_per_voice_before(notes=notes, boundary=Fraction(2))
    assert prev == {0: 64, 1: 55}, prev


def check_last_pitch_per_voice_before_empty_when_nothing_precedes() -> None:
    notes = [_note("2", 72, 0)]
    assert _last_pitch_per_voice_before(notes=notes, boundary=Fraction(1)) == {}


# ---------------------------------------------------------------------------
# Integration: the enumerate-and-rank strettoable subject realises WITHOUT a
# physical_leap once the interior entry seam is reseated. Pre-reseat this FAILS
# (fughetta C 42 carried a 27- and a 25-semitone entry leap).
# ---------------------------------------------------------------------------

def check_fughetta_c_42_interior_entry_seam_within_ceiling() -> None:
    result = compose(
        brief_dict={"genre": "fughetta", "home_key": "C", "seed": 42},
        output_dir=None, trace=False, humanise_profile=None,
    )
    leaps = [
        f for f in result.faults
        if f.kind == "physical_leap" and f.severity == "error"
    ]
    assert leaps == [], (
        "fughetta C 42's strettoable subject must carry no physical_leap after the "
        f"interior development-entry seam reseat; got {[f.detail for f in leaps]}"
    )
