"""The beat-window substrate of the chord identifier (Tier 2, T2).

Split from `interpret_harmony` under M008: this module is about TIME -- laying the notated
beat grid over a movement and weighing what sounds inside each window -- while the identifier
is about NAMING. The grid comes from the movement's own `MetreMap`, the SAME authority that
assigned `tNote.bar`/`beat` (A007), so the two can never drift; the notated beat is one
denominator unit of the metre in force (harmonic_grammar_campaign.md section 5.7, element 1).

Coordinates: movement-relative WHOLE NOTES, the axis of `DecoNote.offset` and
`tHarmony.onset`; offset 0 is the notated bar-1 downbeat (`tMovement.origin_tick`). Beat
boundaries are dyadic rationals (MIDI denominators are powers of two), kept as Fractions
until stored, so `float()` of one is exact.
"""
from __future__ import annotations

from fractions import Fraction

from corpus.tools.canonical.decorate_read import DecoNote
from corpus.tools.canonical.quantise_rebar import MetreMap

# Note offsets/durations are floats rounded to 6 dp upstream; window membership at a boundary
# needs the same tolerance interpret_tonal's bar lookup used.
_OVERLAP_EPS = 1e-9


def beat_windows(metre: MetreMap, sound_lo: float,
                 sound_hi: float) -> list[tuple[Fraction, Fraction]]:
    """The beat-window universe: every [lo, lo + 1/den) intersecting [sound_lo, sound_hi).

    One window per notated beat of the metre in force, per segment of the movement's metre
    map; a metre change lands on a bar boundary by `build_metre_map`'s own validation, so it
    lands on a window boundary too. Leading and trailing silence fall outside the universe;
    interior rests fall inside it, because that time is the movement's own."""
    assert metre.usable, f"beat_windows on an unusable metre map: {metre.reason}"
    assert sound_hi > sound_lo, f"empty sounding extent [{sound_lo}, {sound_hi})"
    out: list[tuple[Fraction, Fraction]] = []
    for index, seg in enumerate(metre.segments):
        beat = Fraction(1, seg.den)
        last = index + 1 == len(metre.segments)
        seg_end = None if last else metre.segments[index + 1].at_whole
        lo = seg.at_whole
        while float(lo) < sound_hi - _OVERLAP_EPS:
            if seg_end is not None and lo >= seg_end:
                break
            hi = lo + beat
            if float(hi) > sound_lo + _OVERLAP_EPS:
                out.append((lo, hi))
            lo = hi
    return out


def window_profiles(ordered: list[DecoNote],
                    windows: list[tuple[Fraction, Fraction]]) -> list[dict[int, float]]:
    """Per window, pitch class -> the duration it sounds inside the window (whole notes).

    One left-to-right sweep: notes enter by onset, leave when their release clears the
    window. The duration is the IOI (`DecoNote.duration`), the same axis the retired slice
    substrate used -- a held note truncated by `durationDoubt` weighs what its stream
    articulates, which for harmony is the faithful axis (the truncation happens exactly when
    another line re-states the sonority)."""
    profiles: list[dict[int, float]] = []
    active: list[DecoNote] = []
    enter = 0
    for lo_f, hi_f in windows:
        lo, hi = float(lo_f), float(hi_f)
        while enter < len(ordered) and ordered[enter].offset < hi - _OVERLAP_EPS:
            active.append(ordered[enter])
            enter += 1
        active = [n for n in active if n.offset + n.duration > lo + _OVERLAP_EPS]
        profile: dict[int, float] = {}
        for n in active:
            mass = min(hi, n.offset + n.duration) - max(lo, n.offset)
            if mass > _OVERLAP_EPS:
                profile[n.pitch_class] = profile.get(n.pitch_class, 0.0) + mass
        profiles.append(profile)
    return profiles


def bass_at(ordered: list[DecoNote], window: tuple[Fraction, Fraction]) -> int:
    """The sounding bass at a span's first instant: the lowest note at the window's opening,
    or -- when the window opens in a rest -- the lowest note of its first onset group."""
    lo, hi = float(window[0]), float(window[1])
    at_open = [n for n in ordered
               if n.offset <= lo + _OVERLAP_EPS and n.offset + n.duration > lo + _OVERLAP_EPS]
    if at_open:
        return min(at_open, key=lambda n: n.midi).midi % 12
    inside = [n for n in ordered if lo - _OVERLAP_EPS < n.offset < hi - _OVERLAP_EPS]
    assert inside, f"span opened on a window with no sounding note at [{lo}, {hi})"
    first_onset = min(n.offset for n in inside)
    group = [n for n in inside if n.offset <= first_onset + _OVERLAP_EPS]
    return min(group, key=lambda n: n.midi).midi % 12
