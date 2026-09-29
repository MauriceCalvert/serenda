"""Falsifiable validator for the computed figuration bass rhythm (#0073).

The renderer computes the bass rhythm from a per-bar budget so it never stalls;
this guard DETECTS a stall if one ever slips through (D010: generators prevent,
guards detect). It rejects the two shapes the operator named -- a bar whose bass
attacks are all one value ("a bar of nothing but crotchets") and an unvaried
multi-bar stretch (the same bass rhythm held too long, the rejected static
bass). `realizer.realize_emit.emit_span` calls it on every realised pedal span,
over the bars whose PLANNED holder walks (`texture.holder_by_bar`: a drone bar is
exempt by design, one re-struck note being its texture), and LOGS each fault as a
warning -- a detector, not a gate (D015). It was silent on the VM path from
398af4af6, which passed every span as a drone, until S1.0 C6. Its must-reject
fixtures are tests/bass_rhythm_test.py (restored 2026-09-15: the originals in
tests/figuration_test.py were deleted with the VM excision)."""

from collections.abc import Sequence
from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_MAX_UNVARIED_BARS,
    FIGURATION_BASS_UNIFORM_MIN_ATTACKS,
)
from common.domain import Note


def bass_rhythm_faults(
    *, notes: list[Note], bars: Sequence[int], bar_length: Fraction, holder_voice: int, pedal_pitch: int,
) -> list[str]:
    """Return one message per unvaried holder bar or stretch among *bars* (absolute bar numbers,
    ascending; an empty list means the holder is varied -- the clean case).

    The HOLDER voice, *holder_voice* -- the line that is NOT the figure, which the caller reads
    off the span's planned texture (its principal, `register.span_frame.texture_of`) and which is never
    re-derived here -- is bucketed into bars. A bar is UNIFORM if it has at least
    FIGURATION_BASS_UNIFORM_MIN_ATTACKS attacks all of one duration; a STRETCH is more than
    FIGURATION_BASS_MAX_UNVARIED_BARS consecutive bars whose onset-ordered rhythm is identical (a
    moved long note is variation, so the rhythm is compared in time order, not as a multiset).
    Both are the stalls #0073 forbids.

    A bar that sounds nothing but *pedal_pitch* is a PEDAL bar: it is judged by neither rule and
    it breaks a stretch. Re-armed at S1.0 C6, the stretch rule fired only on such bars -- a walk
    under a static pedal settles on the pedal tone and holds it -- and Bob judged all five FINE,
    "flagging it penalises a pedal for being a pedal" (2026-09-23). A holder that MOVES in one
    rhythmic cell, its pitches shuffling, is still a stall: that is the dead bass he hears."""
    assert list(bars) == sorted(set(bars)), f"bass_rhythm_faults: bars {list(bars)} must ascend, each once"
    faults: list[str] = []
    per_bar: dict[int, tuple[Fraction, ...]] = {}
    for bar in bars:
        lo: Fraction = (bar - 1) * bar_length
        hi: Fraction = bar * bar_length
        struck: list[tuple[Fraction, Fraction, int]] = sorted(
            (n.onset, n.duration, n.pitch) for n in notes if n.voice == holder_voice and lo <= n.onset < hi)
        if all(pitch == pedal_pitch for _o, _d, pitch in struck):
            continue                        # a silent bar, or a pedal bar
        durs: tuple[Fraction, ...] = tuple(d for _o, d, _p in struck)
        per_bar[bar] = durs
        if len(durs) >= FIGURATION_BASS_UNIFORM_MIN_ATTACKS and len(set(durs)) == 1:
            faults.append(
                f"bar {bar}: figuration bass is {len(durs)} notes of one value "
                f"{durs[0]} -- a uniform bar (#0073)"
            )

    bars_sorted: list[int] = sorted(per_bar)
    i: int = 0
    while i < len(bars_sorted):
        key: tuple[Fraction, ...] = per_bar[bars_sorted[i]]
        j: int = i
        while (
            j + 1 < len(bars_sorted)
            and bars_sorted[j + 1] == bars_sorted[j] + 1
            and per_bar[bars_sorted[j + 1]] == key
        ):
            j += 1
        run_len: int = j - i + 1
        if run_len > FIGURATION_BASS_MAX_UNVARIED_BARS:
            faults.append(
                f"bars {bars_sorted[i]}-{bars_sorted[j]}: figuration bass repeats "
                f"one rhythm for {run_len} bars -- an unvaried stretch (#0073)"
            )
        i = j + 1
    return faults
