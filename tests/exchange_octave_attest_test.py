"""An exchange at the OCTAVE is recovered by the TRADE, not by a vertical octave (#0496, 2026-09-22).

`_INTERVAL_CLASSES` used to map interval 8 to the vertical class {0} and `recover_exchange` asked
whether any octave sonority sounds in the episode. For a 10th or a 12th the class IS the device --
the countersubject can only sit a third or a fifth above the subject by being LIFTED there, so
finding the class is finding the lift. **At the octave there is no lift**: inverting at the octave
leaves the voices exactly as far apart, so a vertical octave is a coincidence, and in two-voice
writing usually an unwanted one.

It cost a real piece. `invention C/1001` seats its exchange on all four repetitions, sounds it, and
is error-clean -- and `--publish` refused it for want of a class-0 vertical, one seed in six of the
invention batch, the moment the operator's 2026-09-22 ruling let the invention deploy exchange at
all.

The repair reads the trade at the span's ENDS rather than counting crossings in between: a
momentary crossing is idiomatic inner-voice motion and says nothing about invertible counterpoint,
while an exchange is by definition a state the span ENDS in.
"""
from fractions import Fraction

from checker.device_attest_recover import recover_exchange
from common.domain import EpisodeSpec, Note, PairedSkeleton

_Q = Fraction(1, 4)
_BL = Fraction(1)


def _episode(*, interval: int) -> EpisodeSpec:
    """A two-bar episode at bar 1 carrying a certified exchange at *interval*."""
    skeleton = PairedSkeleton(
        upper_degrees=(1,), upper_durations=(_Q,), upper_pitch_levels=(0,),
        lower_degrees=(1,), lower_durations=(_Q,), lower_pitch_levels=(0,),
        total_duration=_Q, source="kopfmotiv", lower_onset_offset=Fraction(0))
    return EpisodeSpec(
        start_bar=1, bars=2, from_key="C", to_key="C", lead_voice=0, skeleton=skeleton,
        transposition_interval=-1, repetition_count=2, fragmentation_schedule=(1, 1),
        transform_schedule=("id", "id"), follower_transform_schedule=("id", "id"),
        register={0: (60, 84), 1: (40, 64)}, opening_octave={0: 5, 1: 3},
        exchange_at=1, exchange_interval=interval)


def _pair(v0: list[int], v1: list[int]) -> list[Note]:
    """Two voices, one note each per quarter, sounding together."""
    out: list[Note] = []
    for i, (a, b) in enumerate(zip(v0, v1)):
        onset = _Q * i
        out.append(Note(pitch=a, onset=onset, duration=_Q, voice=0, degree=1, local_key="C"))
        out.append(Note(pitch=b, onset=onset, duration=_Q, voice=1, degree=1, local_key="C"))
    return out


# ---------------------------------------------------------------------------
# The octave: the TRADE is the signature
# ---------------------------------------------------------------------------


def check_an_octave_exchange_holds_when_the_voices_trade() -> None:
    """Voice 0 starts above and ends below. That is the exchange, and there is no vertical
    octave anywhere in it -- which is exactly the case the old test refused."""
    notes = _pair([72, 71, 62, 60], [55, 57, 69, 71])
    verticals = {abs(a - b) % 12 for a, b in zip([72, 71, 62, 60], [55, 57, 69, 71])}
    assert 0 not in verticals, "premise: this fixture sounds no vertical octave at all"
    verdict = recover_exchange(episode=_episode(interval=8), notes=notes, bar_length=_BL)
    assert verdict.holds, f"a trading octave exchange must be recovered: {verdict.reason}"
    assert "trade" in verdict.reason


def check_an_octave_exchange_is_refused_when_the_same_voice_stays_on_top() -> None:
    """REJECT. Voice 0 is above at both ends, so nothing was exchanged -- and a vertical octave
    in the middle must not rescue it, which is the whole point of the repair."""
    notes = _pair([72, 71, 72, 74], [55, 59, 60, 57])
    assert 0 in {abs(a - b) % 12 for a, b in zip([72, 71, 72, 74], [55, 59, 60, 57])}, (
        "premise: this fixture DOES sound a vertical octave, and must be refused anyway"
    )
    verdict = recover_exchange(episode=_episode(interval=8), notes=notes, bar_length=_BL)
    assert not verdict.holds, "the same voice on top at both ends is not an exchange"
    assert "trade" in verdict.reason


def check_a_momentary_crossing_is_not_an_exchange() -> None:
    """REJECT. The voices cross in the middle and cross back. Idiomatic inner-voice motion,
    not invertible counterpoint -- which is why the trade is read at the span's ENDS."""
    notes = _pair([72, 55, 57, 74], [60, 71, 72, 62])
    verdict = recover_exchange(episode=_episode(interval=8), notes=notes, bar_length=_BL)
    assert not verdict.holds, "a crossing that comes back is not a trade"


# ---------------------------------------------------------------------------
# The tenth and twelfth: the vertical CLASS is the signature, unchanged
# ---------------------------------------------------------------------------


def check_the_tenth_still_holds_on_its_vertical_class() -> None:
    """Regression: the lifted intervals are untouched. A third-class vertical recovers the 10th
    even though the voices never trade."""
    notes = _pair([76, 77, 79, 76], [60, 62, 64, 60])
    verdict = recover_exchange(episode=_episode(interval=10), notes=notes, bar_length=_BL)
    assert verdict.holds, verdict.reason
    assert "10th" in verdict.reason


def check_the_tenth_is_refused_without_its_class() -> None:
    """REJECT, and the regression that matters: a TRADE must not rescue a 10th. The 10th's
    signature is the lift, and a trade is what it falls through to."""
    notes = _pair([72, 71, 55, 53], [60, 59, 74, 76])
    verdict = recover_exchange(episode=_episode(interval=10), notes=notes, bar_length=_BL)
    assert not verdict.holds, "a 10th with no third-class vertical must be refused"
    assert "did not seat" in verdict.reason


def check_the_twelfth_still_holds_on_its_vertical_class() -> None:
    """Regression: a fifth-class vertical recovers the 12th."""
    notes = _pair([79, 81, 79, 74], [60, 62, 60, 67])
    verdict = recover_exchange(episode=_episode(interval=12), notes=notes, bar_length=_BL)
    assert verdict.holds, verdict.reason


# ---------------------------------------------------------------------------
# The precondition both share
# ---------------------------------------------------------------------------


def check_one_voice_is_refused_whatever_the_interval() -> None:
    """REJECT. A degraded single line is not a two-voice development, and the interval never
    gets asked about."""
    solo = [Note(pitch=72, onset=_Q * i, duration=_Q, voice=0, degree=1, local_key="C")
            for i in range(4)]
    for interval in (8, 10, 12):
        verdict = recover_exchange(episode=_episode(interval=interval), notes=solo, bar_length=_BL)
        assert not verdict.holds, f"exchange@{interval} must refuse a single voice"
        assert "one voice" in verdict.reason
