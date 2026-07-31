"""The fortspinnung carrier-swap seam reseat.

Split out of `fortspinnung.py` under M008 (#0176), alongside `fortspinnung_layout`. A
carrier swap relocates the running figure between the hands, so the two voices exchange
register roles at the seam; these read the verticals either side of it and shift the
opening whole octaves to meet its predecessor. Pure (A008) -- a move, no behaviour change.
"""
from __future__ import annotations

from dataclasses import replace

from common.domain import Note
from planner.entry_planner_octaves import MAX_SEAM_SHIFT_OCTAVES, seam_octave_shift



def _opening_verticals(notes: list[Note]) -> dict[int, int]:
    """The first (lowest-onset) pitch per voice -- a span's opening vertical, which the seam
    reseat brings within reach of the predecessor's close."""
    first: dict[int, tuple[Fraction, int]] = {}
    for n in notes:
        if n.voice not in first or n.onset < first[n.voice][0]:
            first[n.voice] = (n.onset, n.pitch)
    return {v: p for v, (_o, p) in first.items()}


def closing_verticals(notes: list[Note]) -> dict[int, int]:
    """The last (highest-onset) pitch per voice -- a span's closing vertical, the predecessor
    a following span's seam must reach."""
    last: dict[int, tuple[Fraction, int]] = {}
    for n in notes:
        if n.voice not in last or n.onset > last[n.voice][0]:
            last[n.voice] = (n.onset, n.pitch)
    return {v: p for v, (_o, p) in last.items()}


def reseat_span_seam(
    *, phase_notes: list[Note], prev_close: dict[int, int],
    voice_max_leap: dict[int, int | None], compass: dict[int, tuple[int, int]],
    tracer: Tracer, start_bar: int,
) -> list[Note]:
    """Octave-reseat a span so every voice's OPENING note reaches the realised predecessor
    (``prev_close``) within its physical leap ceiling. The carrier-swap trades the two hands'
    registers at a span seam, so an un-reseated swap can jump a hand past the ceiling (a
    physically unplayable leap, checker ``physical_leap``). Two stages, both octave-only so the
    harmony and every interval CLASS are preserved (L025 -- no new parallel/dissonance), the
    #0150 seam-reseat pattern (``seam_octave_shift``):

    1. WHOLE-span shift (preferred -- preserves the span's vertical spread): the smallest
       octave that reaches the predecessor on every seam voice and keeps every note in compass.
    2. PER-VOICE fallback when no single octave fits (opposing register needs, e.g. the upper
       walk must lift while the lower figure cannot leave the LH compass): shift each voice
       independently, but ONLY ever WIDENING the inter-voice gap -- the upper voice may lift, the
       lower may drop -- so a reseat can never cross the voices (L004).

    A no-op (byte-identical) at the piece open, when already reachable, or when neither stage
    can close the seam (a genuine conflict the checker still reports)."""
    if not prev_close or not phase_notes:
        return phase_notes
    opens: dict[int, int] = _opening_verticals(phase_notes)
    by_voice: dict[int, list[int]] = {}
    for n in sorted(phase_notes, key=lambda x: (x.onset, x.voice)):
        by_voice.setdefault(n.voice, []).append(n.pitch)
    seam: list[int] = [
        v for v in opens if v in prev_close and voice_max_leap.get(v) is not None
    ]
    if not seam or all(abs(opens[v] - prev_close[v]) <= voice_max_leap[v] for v in seam):
        return phase_notes   # no predecessor to reach, or already reachable

    # 1) Whole-span octave shift -- keeps the spread.
    for k in sorted(range(-MAX_SEAM_SHIFT_OCTAVES, MAX_SEAM_SHIFT_OCTAVES + 1), key=abs):
        if k != 0 and all(
            abs(opens[v] + 12 * k - prev_close[v]) <= voice_max_leap[v] for v in seam
        ) and all(
            compass[v][0] <= p + 12 * k <= compass[v][1]
            for v, ps in by_voice.items() for p in ps
        ):
            tracer.trace_decision(
                f"L2t fortspinnung span at bar {start_bar}: octave reseated {k:+d} so the "
                f"carrier-swap seam stays within the physical leap ceiling (D002, #0150 pattern)"
            )
            return [replace(n, pitch=n.pitch + 12 * k) for n in phase_notes]

    # 2) Per-voice fallback -- widen the gap only (upper lifts, lower drops), never cross.
    order: list[int] = sorted(by_voice)   # index 0 = upper (voice 0), last = lower
    shifts: dict[int, int] = {}
    for idx, v in enumerate(order):
        if v not in seam:
            continue
        k = seam_octave_shift(
            pitches=by_voice[v], prev_pitch=prev_close[v],
            max_leap=voice_max_leap[v], compass=compass[v],
        )
        widens: bool = (k > 0) if idx == 0 else (k < 0)   # upper up, lower down
        if k != 0 and widens:
            shifts[v] = k
    if not shifts:
        return phase_notes
    tracer.trace_decision(
        f"L2t fortspinnung span at bar {start_bar}: per-voice reseated {shifts} so the "
        f"carrier-swap seam stays within the physical leap ceiling (D002, #0150 pattern)"
    )
    return [replace(n, pitch=n.pitch + 12 * shifts.get(n.voice, 0)) for n in phase_notes]
