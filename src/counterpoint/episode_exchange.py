"""Construct-and-select for D3 episode voice-exchange (design S15 step 2).

The compose-hot-path heart of D3. The episode renderer already extracts the
developed material -- a zone slice of the subject (upper) and its concurrent
countersubject (lower), transposed to the sequence rung (render_repetition_frame
sl.*_deg_t / *_pls_t / *_dur). This layer takes those two realised lines and
builds the candidate ARRANGEMENTS -- plain (subject over its CS) and the voice
EXCHANGE at each classical double-counterpoint interval (8/10/12) -- then
re-CERTIFIES each on its realised pitches with certify_slice. Whole-pair
invertibility does NOT entail fragment invertibility (S14), and the pair's cert
is dropped before the renderer anyway, so the slice is re-certified from
scratch, never trusted from the profile.

`certified_exchanges` returns the clean candidates ranked (exchange first --
deploy the intricacy -- then plain); an empty result is the subject-selection
signal that replaces the organum fallback (#0312), never a degraded seat. The
caller (the S15 step-2 wiring in render_repetition_solve) selects and seats.

The exchange derivative is built through certify's own seam (exchange_shift + the
diatonic degree wrap) at certify's canonical anchors, so a whole-statement
exchange here yields the SAME verdict invertibility_profile does -- the class
verdict is register-invariant (S5). Absolute register / range is the renderer's
concern at seat time (S15 step 2), so certify_slice is called class-only here.
The slice's local spelling frame (warrant on a non-tonic rung) stays the S15
deferred item: this realises in one key, as certify does.
"""
from __future__ import annotations

from dataclasses import dataclass

from counterpoint.certify import (
    INTERVAL_NUMBER,
    _CS_ANCHOR_OCT,
    _SUBJECT_ANCHOR_OCT,
    exchange_shift,
)
from counterpoint.certify_slice import SliceVoice, slice_faults

# interval number (8/10/12) -> diatonic step (7/9/11), certify's inverse map.
_STEP: dict[int, int] = {n: d for d, n in INTERVAL_NUMBER.items()}
_DCP_INTERVALS: tuple[int, ...] = tuple(INTERVAL_NUMBER.values())   # (8, 10, 12)


@dataclass(frozen=True)
class Arrangement:
    """One realised candidate for a fragment: plain, or a certified exchange."""
    kind: str                    # "plain" or "exchange@8" / "@10" / "@12"
    distance: int | None         # inversion interval number; None for plain
    voices: list[SliceVoice]     # [upper, lower], ready to realise / seat
    clean: bool                  # certify_slice reports no D3-hard fault


def _exchanged(subject: SliceVoice, cs: SliceVoice, interval: int) -> list[SliceVoice]:
    """The CS lifted a genuine voice exchange above the subject at *interval* --
    certify's derivative construction on the two lines, at certify's canonical
    anchors so the class verdict matches invertibility_profile exactly."""
    s_deg, s_dur, s_pls, _ = subject
    c_deg, c_dur, c_pls, _ = cs
    shift: int = exchange_shift(
        subject_degrees=s_deg, subject_pitch_levels=s_pls,
        cs_degrees=c_deg, cs_pitch_levels=c_pls, distance=_STEP[interval],
    )
    lifted: list[int] = [((d - 1 + shift) % 7) + 1 for d in c_deg]
    base: int = _CS_ANCHOR_OCT * 7 + (c_deg[0] - 1) + shift
    return [(lifted, c_dur, c_pls, base // 7), (s_deg, s_dur, s_pls, _SUBJECT_ANCHOR_OCT)]


def _judge(
    kind: str, distance: int | None, voices: list[SliceVoice],
    key: str, metre: tuple[int, int],
) -> Arrangement:
    clean: bool = not slice_faults(voices=voices, key=key, metre=metre)
    return Arrangement(kind=kind, distance=distance, voices=voices, clean=clean)


def candidate_arrangements(
    subject: SliceVoice, cs: SliceVoice, key: str, metre: tuple[int, int],
    intervals: tuple[int, ...] = _DCP_INTERVALS,
) -> list[Arrangement]:
    """Every candidate for the fragment: plain, then the exchange at each DCP
    interval -- each carrying its own re-certified certify_slice verdict."""
    out: list[Arrangement] = [_judge("plain", None, [subject, cs], key, metre)]
    for interval in intervals:
        out.append(_judge(
            f"exchange@{interval}", interval,
            _exchanged(subject=subject, cs=cs, interval=interval), key, metre,
        ))
    return out


def _score(arrangement: Arrangement, key: str, metre: tuple[int, int]) -> int:
    from theory.harmony import realise_statement_voices
    from counterpoint.objective_realised import objective_score
    notes = realise_statement_voices(voices=arrangement.voices, key=key, metre=metre)
    return objective_score(notes=notes, metre=metre)


def certified_exchanges(
    subject: SliceVoice, cs: SliceVoice, key: str, metre: tuple[int, int],
    intervals: tuple[int, ...] = _DCP_INTERVALS,
) -> list[Arrangement]:
    """The CLEAN candidates ranked by the realised OBJECTIVE (objective_realised,
    the ear-tuned SG scale), best first; ties break exchange-before-plain then
    wider interval, for determinism. Empty = no clean seat (the subject-selection
    signal that replaces organum). The caller filters by device (a trade wants an
    exchange, a plain-transposed sequence wants plain) then takes the best."""
    clean: list[Arrangement] = [
        a for a in candidate_arrangements(subject, cs, key, metre, intervals) if a.clean
    ]
    return sorted(
        clean,
        key=lambda a: (-_score(a, key, metre), a.distance is None, -(a.distance or 0)),
    )
