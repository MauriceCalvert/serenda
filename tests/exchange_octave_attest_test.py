"""An exchange at the OCTAVE is recovered by the TRADE of MATERIAL, not by a vertical octave and
not by which voice is on top (#0496, 2026-09-22).

`_INTERVAL_CLASSES` used to map interval 8 to the vertical class {0} and `recover_exchange` asked
whether any octave sonority sounds in the episode. For a 10th or a 12th the class IS the device --
the countersubject can only sit a third or a fifth above the subject by being LIFTED there, so
finding the class is finding the lift. **At the octave there is no lift**: inverting at the octave
leaves the voices exactly as far apart, so a vertical octave is a coincidence. It cost a real piece:
`invention C/1001` seats its exchange, sounds it, is error-clean, and `--publish` refused it.

**The first repair read the trade as a change of which voice is ON TOP, and it could never pass.**
The certified exchange keeps both voices in their own registers and ranks any candidate that
crosses them last (`render_certified_context.crossing_faults`, a cost since 2026-10-07), so the
top voice does not change. Composed
at `4680697a4` it still refused `invention C/1001` and newly refused the octave exchange of every
duetto. What an octave exchange changes is WHO SOUNDS THE LINE: from `exchange_at` the other voice
opens the leader's line. The fixtures below are the notes of those real pieces.
"""
from dataclasses import replace
from fractions import Fraction

from checker.device_attest_recover import recover_exchange
from common.domain import EpisodeSpec, Note, PairedSkeleton

_Q = Fraction(1, 4)
_BL = Fraction(1)
_METRE: tuple[int, int] = (4, 4)
# C major degree of each pitch class the fixtures sound (F#3 is the raised 4th).
_DEGREE_IN_C: dict[int, int] = {0: 1, 2: 2, 4: 3, 5: 4, 6: 4, 7: 5, 9: 6, 11: 7}


def _notes(rows: list[tuple[float, int, float, int]]) -> list[Note]:
    """(offset, midi, duration, voice) rows, as the `.note` prints them, back into Notes in C."""
    return [Note(pitch=m, onset=Fraction(o).limit_denominator(64),
                 duration=Fraction(d).limit_denominator(64), voice=v,
                 degree=_DEGREE_IN_C[m % 12], local_key="C")  # lawcheck: L028 midi -> pitch class
            for o, m, d, v in rows]


# `invention C/1001` bars 11-12, exchange@8: four half-bar reps, lead voice 0, exchange_at 2.
# Reps 0-1: voice 0 sounds the line G-F-E-G. Reps 2-3: voice 1 sounds it (G3-F3, G3-F#3), and
# voice 0 takes the countersubject ABOVE it -- the voices never cross.
_C1001: list[tuple[float, int, float, int]] = [
    (10, 67, 0.125, 0), (10.125, 65, 0.0625, 0), (10.1875, 64, 0.0625, 0), (10.25, 67, 0.25, 0),
    (10.5, 67, 0.125, 0), (10.625, 65, 0.0625, 0), (10.6875, 64, 0.0625, 0), (10.75, 67, 0.0625, 0),
    (10.8125, 69, 0.0625, 0), (10.875, 71, 0.0625, 0), (10.9375, 72, 0.0625, 0), (11, 64, 0.125, 0),
    (11.125, 62, 0.0625, 0), (11.1875, 60, 0.0625, 0), (11.25, 59, 0.125, 0), (11.375, 57, 0.125, 0),
    (11.5, 64, 0.125, 0), (11.625, 62, 0.375, 0),
    (10, 52, 0.125, 1), (10.125, 50, 0.125, 1), (10.25, 52, 0.0625, 1), (10.3125, 50, 0.125, 1),
    (10.4375, 48, 0.0625, 1), (10.5, 52, 0.125, 1), (10.625, 50, 0.125, 1), (10.75, 52, 0.25, 1),
    (11, 55, 0.125, 1), (11.125, 53, 0.375, 1), (11.5, 55, 0.125, 1), (11.625, 54, 0.0625, 1),
    (11.6875, 55, 0.0625, 1), (11.75, 57, 0.125, 1), (11.875, 59, 0.125, 1),
]

# `duetto C/1000` bars 8-9 (the first 1.5 bars), exchange@8: half-bar reps, lead voice 0,
# exchange_at 1. Rep 0 states the line in voice 0 (C5 C6 B5 ...). Rep 1, the FIRST exchange rep,
# fell to the broken-chord arpeggio (D5 F4 A4 F4 D4 over a held D3) and traded nothing; rep 2
# traded (voice 1: C3 C4 B3 under C5 C5 D5 ...).
_D1000: list[tuple[float, int, float, int]] = [
    (7, 72, 0.125, 0), (7.125, 84, 0.0625, 0), (7.1875, 83, 0.0625, 0), (7.25, 84, 0.125, 0),
    (7.375, 86, 0.0625, 0), (7.4375, 88, 0.0625, 0), (7.5, 74, 0.125, 0), (7.625, 65, 0.0625, 0),
    (7.6875, 69, 0.125, 0), (7.8125, 65, 0.125, 0), (7.9375, 62, 0.0625, 0), (8, 72, 0.0625, 0),
    (8.0625, 72, 0.125, 0), (8.1875, 74, 0.0625, 0), (8.25, 76, 0.0625, 0), (8.3125, 77, 0.125, 0),
    (8.4375, 79, 0.0625, 0),
    (7, 48, 0.0625, 1), (7.0625, 48, 0.125, 1), (7.1875, 50, 0.0625, 1), (7.25, 52, 0.0625, 1),
    (7.3125, 52, 0.125, 1), (7.4375, 50, 0.0625, 1), (7.5, 50, 0.125, 1), (7.625, 50, 0.25, 1),
    (7.875, 50, 0.125, 1), (8, 48, 0.125, 1), (8.125, 60, 0.0625, 1), (8.1875, 59, 0.3125, 1),
]


def _c1001_episode(*, exchange_at: int = 2, transforms: tuple[str, ...] = ("original",) * 4,
                   repetition_count: int = 4) -> EpisodeSpec:
    """invention C/1001's exchange episode, as its plan carried it (cut to *repetition_count*)."""
    skeleton = PairedSkeleton(
        upper_degrees=(5, 6, 7, 5), upper_pitch_levels=(0, -1, -2, 0),
        upper_durations=(Fraction(1, 8), Fraction(1, 16), Fraction(1, 16), Fraction(1, 16)),
        lower_degrees=(3, 4, 3), lower_pitch_levels=(0, -1, 0),
        lower_durations=(Fraction(1, 8), Fraction(1, 8), Fraction(1, 16)),
        total_duration=Fraction(1, 2), source="inverted_kopfmotiv",
        lower_onset_offset=Fraction(1, 8))
    return EpisodeSpec(
        start_bar=11, bars=2, from_key="C", to_key="C", lead_voice=0, follower_voice=1, skeleton=skeleton,
        transposition_interval=0, repetition_count=repetition_count,
        fragmentation_schedule=(4, 4, 2, 2)[:repetition_count],
        transform_schedule=transforms[:repetition_count],
        follower_transform_schedule=transforms[:repetition_count],
        register={0: (62, 75), 1: (47, 58)}, opening_octave={0: 4, 1: 3},
        exchange_at=exchange_at, exchange_interval=8)


def _d1000_episode(*, repetition_count: int) -> EpisodeSpec:
    """duetto C/1000's first exchange episode, cut to *repetition_count* reps."""
    skeleton = PairedSkeleton(
        upper_degrees=(1, 1, 7, 1, 2, 3), upper_pitch_levels=(0, 7, 6, 7, 8, 9),
        upper_durations=(Fraction(1, 8), Fraction(1, 16), Fraction(1, 16), Fraction(1, 8),
                         Fraction(1, 16), Fraction(1, 16)),
        lower_degrees=(1, 1, 3, 2), lower_pitch_levels=(0, 0, 2, 1),
        lower_durations=(Fraction(1, 16), _Q, Fraction(1, 8), Fraction(1, 16)),
        total_duration=Fraction(1, 2), source="kopfmotiv", lower_onset_offset=_Q)
    frag: tuple[int, ...] = (6, 6, 3)[:repetition_count]
    return EpisodeSpec(
        start_bar=8, bars=2, from_key="C", to_key="C", lead_voice=0, follower_voice=1, skeleton=skeleton,
        transposition_interval=0, repetition_count=repetition_count, fragmentation_schedule=frag,
        transform_schedule=("original",) * repetition_count,
        follower_transform_schedule=("original",) * repetition_count,
        register={0: (60, 84), 1: (40, 64)}, opening_octave={0: 5, 1: 3},
        exchange_at=1, exchange_interval=8)


# ---------------------------------------------------------------------------
# The octave: the TRADE of material is the signature
# ---------------------------------------------------------------------------


def check_the_top_voice_never_changes_in_a_real_octave_exchange() -> None:
    """The premise that killed the first repair: on the real surface voice 0 is above voice 1 at
    every two-voice onset of the episode, so a 'which voice is on top' test can never find it."""
    notes = _notes(_C1001)
    for t in sorted({n.onset for n in notes}):
        sounding = [n for n in notes if n.onset <= t < n.onset + n.duration]
        if len({n.voice for n in sounding}) == 2:
            assert max(sounding, key=lambda n: n.pitch).voice == 0, f"a crossing at {t}"


def check_an_octave_exchange_holds_when_the_other_voice_opens_the_line() -> None:
    """invention C/1001: from rep 2 voice 1 attacks the line's opening G and falls, as the
    skeleton does. The piece `--publish` refused twice is recovered."""
    verdict = recover_exchange(
        episode=_c1001_episode(), notes=_notes(_C1001), bar_length=_BL, metre=_METRE)
    assert verdict.holds, f"a traded octave exchange must be recovered: {verdict.reason}"
    assert "trades" in verdict.reason


def check_a_duetto_octave_exchange_holds_on_its_traded_rep() -> None:
    """duetto C/1000: rep 1 fell to the arpeggio, rep 2 traded -- ANY traded rep holds it, as
    a lifted interval holds on its class anywhere in the episode."""
    verdict = recover_exchange(
        episode=_d1000_episode(repetition_count=3), notes=_notes(_D1000), bar_length=_BL,
        metre=_METRE)
    assert verdict.holds, verdict.reason


def check_an_exchange_rep_that_fell_to_the_arpeggio_is_refused() -> None:
    """REJECT, on real notes. Cut duetto C/1000's episode to its first two reps and its only
    exchange rep is the broken chord: voice 1 holds D3 where it should open the line on C, so
    nothing traded. A vertical octave (C5 over C3 at bar 8) must not rescue it."""
    verdict = recover_exchange(
        episode=_d1000_episode(repetition_count=2), notes=_notes(_D1000), bar_length=_BL,
        metre=_METRE)
    assert not verdict.holds, "an exchange rep realised by the arpeggio traded nothing"
    assert "never trades" in verdict.reason


def check_the_line_staying_in_the_lead_voice_is_refused() -> None:
    """REJECT. The same C/1001 notes, but read as if the exchange were planned at rep 0: reps 0-1
    open the line in voice 0, the LEAD voice, so at those reps nothing has moved -- and reps 2-3 alone
    would hold it. With exchange_at 0 the reps 0-1 must not count; rep 2 still trades, so the
    control is to strip reps 2-3 from the notes and see the verdict fall."""
    early = [row for row in _C1001 if row[0] < 11]
    verdict = recover_exchange(
        episode=_c1001_episode(exchange_at=0), notes=_notes(early), bar_length=_BL, metre=_METRE)
    assert not verdict.holds, "a line that never leaves the lead voice is not an exchange"


def check_an_augment_before_the_exchange_widens_the_windows_it_searches() -> None:
    """A generic rep under an augment may advance TWO spans, which no plan can know. Cut C/1001 to
    three reps and move rep 2's trade one span late: with an augment scheduled before it the trade
    is found; with none the only window searched is empty, and the same notes are REFUSED."""
    late = _notes([(o + 0.5 if o >= 11 else o, m, d, v) for o, m, d, v in _C1001 if o < 11.5])
    plain = _c1001_episode(repetition_count=3)
    augmented = _c1001_episode(repetition_count=3, transforms=("augment",) + ("original",) * 3)
    assert not recover_exchange(episode=plain, notes=late, bar_length=_BL, metre=_METRE).holds
    assert recover_exchange(episode=augmented, notes=late, bar_length=_BL, metre=_METRE).holds


def check_a_trade_by_a_part_outside_the_planned_pair_is_refused() -> None:
    """REJECT (nvoice_parts.md S10.6 item 122). The trade is read from the episode's PLANNED follower
    (`EpisodeSpec.follower_voice`), never from whichever other part sounds: C/1001's notes, where part 1 trades
    the line, under a three-part plan whose pair is lead 0 and follower 2 -- the planned follower never opens the
    line, so the exchange does not hold (reading the other sounding part would have accepted part 1). The control:
    the same notes with part 1's line sounded by part 2 hold."""
    planned_0_2 = replace(_c1001_episode(), follower_voice=2)
    outside = recover_exchange(episode=planned_0_2, notes=_notes(_C1001), bar_length=_BL, metre=_METRE)
    assert not outside.holds, "a trade by a part outside the planned pair was taken for the exchange"
    assert "never trades" in outside.reason
    in_pair = _notes([(o, m, d, 2 if v == 1 else v) for o, m, d, v in _C1001])
    assert recover_exchange(episode=planned_0_2, notes=in_pair, bar_length=_BL, metre=_METRE).holds


# ---------------------------------------------------------------------------
# The tenth and twelfth: the vertical CLASS is the signature, unchanged
# ---------------------------------------------------------------------------


def _episode(*, interval: int) -> EpisodeSpec:
    """A two-bar episode at bar 1 carrying a certified exchange at *interval*."""
    skeleton = PairedSkeleton(
        upper_degrees=(1,), upper_durations=(_Q,), upper_pitch_levels=(0,),
        lower_degrees=(1,), lower_durations=(_Q,), lower_pitch_levels=(0,),
        total_duration=_Q, source="kopfmotiv", lower_onset_offset=Fraction(0))
    return EpisodeSpec(
        start_bar=1, bars=2, from_key="C", to_key="C", lead_voice=0, follower_voice=1, skeleton=skeleton,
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


def check_the_tenth_still_holds_on_its_vertical_class() -> None:
    """Regression: the lifted intervals are untouched. A third-class vertical recovers the 10th."""
    notes = _pair([76, 77, 79, 76], [60, 62, 64, 60])
    verdict = recover_exchange(episode=_episode(interval=10), notes=notes, bar_length=_BL,
                               metre=_METRE)
    assert verdict.holds, verdict.reason
    assert "10th" in verdict.reason


def check_the_tenth_is_refused_without_its_class() -> None:
    """REJECT: a 10th with no third-class vertical, which is what it falls through to."""
    notes = _pair([72, 71, 55, 53], [60, 59, 74, 76])
    verdict = recover_exchange(episode=_episode(interval=10), notes=notes, bar_length=_BL,
                               metre=_METRE)
    assert not verdict.holds, "a 10th with no third-class vertical must be refused"
    assert "did not seat" in verdict.reason


def check_the_twelfth_still_holds_on_its_vertical_class() -> None:
    """Regression: a fifth-class vertical recovers the 12th."""
    notes = _pair([79, 81, 79, 74], [60, 62, 60, 67])
    verdict = recover_exchange(episode=_episode(interval=12), notes=notes, bar_length=_BL,
                               metre=_METRE)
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
        verdict = recover_exchange(episode=_episode(interval=interval), notes=solo, bar_length=_BL,
                                   metre=_METRE)
        assert not verdict.holds, f"exchange@{interval} must refuse a single voice"
        assert "one voice" in verdict.reason
