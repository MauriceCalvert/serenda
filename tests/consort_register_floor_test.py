"""#0079: consort voices kept inside their scored instrument's compass.

The #0074 per-voice compass gate exposed the prevention side this finding
owns: the exposition octave selection stacked each lower voice one octave
below the first (``octave = first - (voice - first)``), blind to the
instrument actually scored to it, so a three-voice recorder consort wrote
voices a third-to-a-sixth below their floor. The fix seats every voice in
the compass of the instrument it rides (A006, via the scoring model) at the
point the octave is chosen (D010 prevent), voice-agnostically (D011).

FALSIFIABILITY (CLAUDE.md: a validator that never fails proves nothing):
``check_old_blind_stack_was_below_floor`` reconstructs the pre-fix blind
octave stack on the real sinfonia consort band and asserts it DID drive a
voice below its floor -- the exact defect. If a regression restored the
blind stack, the prevention checks below would fire; this fixture proves
they have teeth by exhibiting the input they must reject.
"""
from __future__ import annotations

from fractions import Fraction

from common.domain import Instrument, Scoring
from episode.episode_renderer import best_octave_shift_into_compass
from exordium.exordium_writer import (
    _anchor_octave_in_band,
    _pick_voice_octave,
)
from subject_generator.subject_writer import degrees_to_midi_with_octave

# A recorder consort (alto / tenor / bass), each its own physical body. This
# was the original #0079 case and remains the falsifiability fixture because
# its ranges exhibit the below-floor defect; the sinfonia default has since
# moved to a flute/oboe/bassoon wind trio (2026-06-25), but the register-floor
# logic is instrument-agnostic, so the recorder band still proves it has teeth.
_ALTO: tuple[int, int] = (65, 88)
_TENOR: tuple[int, int] = (60, 83)
_BASS: tuple[int, int] = (53, 76)


def _consort_scoring() -> Scoring:
    def _rec(name: str, lo: int, hi: int) -> Instrument:
        return Instrument(
            name=name, sounding_low=lo, sounding_high=hi,
            written_low=lo, written_high=hi, transposition=0,
            monophonic=True, body=name,
        )

    return Scoring(
        assignments={
            0: _rec(name="recorder_alto", lo=_ALTO[0], hi=_ALTO[1]),
            1: _rec(name="recorder_tenor", lo=_TENOR[0], hi=_TENOR[1]),
            2: _rec(name="recorder_bass", lo=_BASS[0], hi=_BASS[1]),
        },
        preferences={0: "high", 1: "mid", 2: "low"},
    )


# A descending-then-rising diatonic subject in C major whose opening degree
# is the tonic and whose contour reaches a sixth below the opening (pitch
# level -5): blind-stacking it onto the tenor / bass floor drops the low
# notes below the instrument.
_DEGREES: list[int] = [1, 7, 6, 5, 6, 7, 1, 2, 3]
_PITCH_LEVELS: list[int] = [0, -1, -2, -3, -2, -1, 0, 1, 2]
_KEY: str = "C"


def _line(opening_octave: int) -> list[int]:
    return degrees_to_midi_with_octave(
        degrees=_DEGREES, pitch_levels=_PITCH_LEVELS, home_key=_KEY,
        opening_degree=_DEGREES[0], opening_octave=opening_octave,
    )


class CheckConsortFloorPrevention:
    """The octave selection keeps each consort voice on its own instrument."""

    def check_first_voice_picks_in_compass(self) -> None:
        # The alto opens the exposition; its octave must seat the whole line
        # inside [65, 88], reached through the scored instrument's band.
        octave: int = _pick_voice_octave(
            degrees=_DEGREES, pitch_levels=_PITCH_LEVELS, home_key=_KEY,
            opening_degree=_DEGREES[0], default_octave=4,
            floor=_ALTO[0], ceiling=_ALTO[1],
        )
        line: list[int] = _line(opening_octave=octave)
        assert all(_ALTO[0] <= p <= _ALTO[1] for p in line), (
            f"alto exposition line {line} left its compass {_ALTO}"
        )

    def check_lower_voices_anchored_into_their_band(self) -> None:
        # The tenor and the bass are the voices the blind stack used to drop
        # below their floor. Anchoring the stacked preference into each one's
        # OWN band must keep every note in compass.
        for band in (_TENOR, _BASS):
            stacked_below_floor: int = 2  # an octave the blind stack reaches
            octave: int = _anchor_octave_in_band(
                degrees=_DEGREES, pitch_levels=_PITCH_LEVELS, home_key=_KEY,
                preferred_octave=stacked_below_floor,
                floor=band[0], ceiling=band[1],
            )
            line: list[int] = _line(opening_octave=octave)
            assert all(band[0] <= p <= band[1] for p in line), (
                f"voice on {band} placed out of compass: line {line}"
            )

    def check_octave_shift_lifts_a_below_floor_line(self) -> None:
        # best_octave_shift_into_compass is the episode/entry emit-time lift.
        # A bass line realised an octave too low must be lifted back in.
        too_low: list[int] = [p - 12 for p in _line(opening_octave=4)]
        shift: int = best_octave_shift_into_compass(
            pitches=too_low, compass=_BASS,
        )
        lifted: list[int] = [p + 12 * shift for p in too_low]
        breach: int = sum(
            max(0, _BASS[0] - p) + max(0, p - _BASS[1]) for p in lifted
        )
        # No integer octave can do better than this minimal breach; assert the
        # lift achieves that minimum (and, for this line, zero).
        best: int = min(
            sum(max(0, _BASS[0] - (p + 12 * s)) + max(0, (p + 12 * s) - _BASS[1])
                for p in too_low)
            for s in range(-8, 9)
        )
        assert breach == best == 0, (
            f"shift left bass line breaching its compass: breach {breach}, "
            f"best achievable {best}"
        )

    def check_keyboard_shift_is_a_no_op(self) -> None:
        # A keyboard's single wide body never triggers the lift: a line
        # already inside the union compass yields a zero shift (byte-identity).
        keyboard_union: tuple[int, int] = (29, 89)
        line: list[int] = _line(opening_octave=4)
        assert all(keyboard_union[0] <= p <= keyboard_union[1] for p in line)
        assert best_octave_shift_into_compass(
            pitches=line, compass=keyboard_union,
        ) == 0


class CheckFalsifiability:
    """The prevention checks must reject the pre-fix behaviour."""

    def check_old_blind_stack_was_below_floor(self) -> None:
        # Reconstruct the retired exposition stack: voice 0 picks an in-band
        # octave, each lower voice is octave = first - (voice - first). On the
        # tenor / bass this dropped the line below the floor -- the defect the
        # prevention checks above must now forbid.
        scoring: Scoring = _consort_scoring()
        first_octave: int = _pick_voice_octave(
            degrees=_DEGREES, pitch_levels=_PITCH_LEVELS, home_key=_KEY,
            opening_degree=_DEGREES[0], default_octave=4,
            floor=_ALTO[0], ceiling=_ALTO[1],
        )
        below_floor_found: bool = False
        for voice in (1, 2):
            blind_octave: int = first_octave - voice
            line: list[int] = _line(opening_octave=blind_octave)
            inst = scoring.assignments[voice]
            if min(line) < inst.sounding_low:
                below_floor_found = True
        assert below_floor_found, (
            "the reconstructed blind octave stack did NOT fall below any "
            "consort floor -- this falsifiability fixture no longer exhibits "
            "the defect it must guard against; choose a tighter subject/band"
        )

    def check_anchor_beats_the_blind_stack(self) -> None:
        # On the same input the band anchor must keep the voice in compass
        # where the blind stack did not -- the fix, demonstrated.
        first_octave: int = _pick_voice_octave(
            degrees=_DEGREES, pitch_levels=_PITCH_LEVELS, home_key=_KEY,
            opening_degree=_DEGREES[0], default_octave=4,
            floor=_ALTO[0], ceiling=_ALTO[1],
        )
        for band, voice in ((_TENOR, 1), (_BASS, 2)):
            blind_octave: int = first_octave - voice
            anchored: int = _anchor_octave_in_band(
                degrees=_DEGREES, pitch_levels=_PITCH_LEVELS, home_key=_KEY,
                preferred_octave=blind_octave,
                floor=band[0], ceiling=band[1],
            )
            anchored_line: list[int] = _line(opening_octave=anchored)
            assert all(band[0] <= p <= band[1] for p in anchored_line), (
                f"anchor failed to seat voice {voice} in {band}: "
                f"{anchored_line}"
            )
