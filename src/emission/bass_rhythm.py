"""Falsifiable validator for the computed figuration bass rhythm (#0073).

The renderer computes the bass rhythm from a per-bar budget so it never stalls;
this guard DETECTS a stall if one ever slips through (D010: generators prevent,
guards detect). It rejects the two shapes the operator named — a bar whose bass
attacks are all one value ("a bar of nothing but crotchets") and an unvaried
multi-bar stretch (the same bass rhythm held too long, the rejected static
bass). `realizer.realize_emit.emit_span` calls it on every realised span whose holder
is not a drone and LOGS each fault as a warning -- a detector, not a gate (D015); a
drone holder is exempt by design (one held note is its texture). Its must-reject
fixtures are tests/bass_rhythm_test.py (restored 2026-09-15: the originals in
tests/figuration_test.py were deleted with the VM excision)."""

from fractions import Fraction

from common.constants import (
    FIGURATION_BASS_MAX_UNVARIED_BARS,
    FIGURATION_BASS_UNIFORM_MIN_ATTACKS,
)
from common.domain import FigurationSpec, Note


def bass_rhythm_faults(
    notes: list[Note],
    spec: FigurationSpec,
    bar_length: Fraction,
) -> list[str]:
    """Return one message per unvaried figuration-bass bar or stretch in *spec*
    (an empty list means the bass is varied — the clean case).

    The WALK voice (the slow melodic line, not the running figure) is bucketed
    into bars. A bar is UNIFORM if it has at least FIGURATION_BASS_UNIFORM_MIN_ATTACKS
    attacks all of one duration; a STRETCH is more than FIGURATION_BASS_MAX_UNVARIED_BARS
    consecutive bars whose onset-ordered rhythm is identical (a moved long note
    is variation, so the rhythm is compared in time order, not as a multiset).
    Both are the stalls #0073 forbids.

    The walk voice follows the span's register role (finding #0072): it is
    ``1 - lead_voice`` (the lower voice) when the soprano leads and ``lead_voice``
    (the upper voice) when the bass leads — the line that is NOT the figure."""
    figure_voice: int = spec.lead_voice if spec.lead_role == "soprano" else 1 - spec.lead_voice
    bass_voice: int = 1 - figure_voice
    faults: list[str] = []
    per_bar: dict[int, tuple[Fraction, ...]] = {}
    for bar in range(spec.start_bar, spec.start_bar + spec.bars):
        lo: Fraction = (bar - 1) * bar_length
        hi: Fraction = bar * bar_length
        durs: tuple[Fraction, ...] = tuple(
            d for _o, d in sorted(
                (n.onset, n.duration) for n in notes
                if n.voice == bass_voice and lo <= n.onset < hi
            )
        )
        if not durs:
            continue
        per_bar[bar] = durs
        if len(durs) >= FIGURATION_BASS_UNIFORM_MIN_ATTACKS and len(set(durs)) == 1:
            faults.append(
                f"bar {bar}: figuration bass is {len(durs)} notes of one value "
                f"{durs[0]} — a uniform bar (#0073)"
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
                f"one rhythm for {run_len} bars — an unvaried stretch (#0073)"
            )
        i = j + 1
    return faults
