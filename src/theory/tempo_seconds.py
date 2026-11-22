"""The BREATH CLOCK: a planned duration read in seconds at the brief's tempo -- the one declared L028 site of his
30-second rule (docs/Tier1_Normative/laws.md L028, stage BR of the N-voice parts lane).

His rule (2026-10-01) is stated in TIME: "after 30 seconds of continuous motion, start looking for a place to place a
breath". The plan is in whole notes and the tempo is the brief's quarter bpm (`ResolvedBrief.tempo_bpm`, the ONE
clock: the CLI `--tempo` and the humanised rubato are playback dials that move no breath), so the time decision crosses
two units at exactly this one site, which declares itself on its line. The phrase-breath plan and the breath report
call `seconds_of`. Composer duration targets and reports use the same conversion with playback tempo
(operator ruling 2026-11-21). Exact Fractions: two Q1 breaths sit at
exactly 30 s, so a float would decide them by rounding.
"""
from fractions import Fraction

from common.ticks import Ticks

# A whole note is four quarters and a minute is sixty seconds: one whole at one quarter per minute lasts 240 s.
_SECONDS_PER_WHOLE_AT_ONE_QPM: int = 240


def seconds_of(*, duration: Fraction | Ticks, tempo_bpm: int) -> Fraction:
    """*duration* (whole notes, exact: a Fraction or a Ticks) in seconds at *tempo_bpm* quarters per minute, exact.

    Seconds are not whole-note time, so the product is taken as a Fraction whatever the duration's carrier: a
    Ticks over a tempo that does not divide it would be refused as off the grid, and rightly, since 45/28 s is no
    time on the grid at all."""
    assert isinstance(duration, (Fraction, Ticks)) and duration >= 0, (
        f"seconds_of: the duration {duration!r} must be an exact, non-negative Fraction or Ticks of whole notes (a "
        f"float would decide a breath at exactly 30 s by rounding): pass the plan's own value")
    assert isinstance(tempo_bpm, int) and tempo_bpm > 0, (
        f"seconds_of: the tempo {tempo_bpm!r} must be a positive whole quarter bpm, the brief's `tempo_bpm`")
    return Fraction(duration) * _SECONDS_PER_WHOLE_AT_ONE_QPM / tempo_bpm  # lawcheck: L028 the brief's tempo converts a written span to elapsed time
