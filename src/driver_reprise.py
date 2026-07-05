"""Reprise (repeat-realisation) and fault-to-trace transforms for the driver.

Split out of ``driver`` (M008 size). ``_expand_reprises`` / ``_expand_reprise_labels``
realise binary repeats at performance time (A004); ``_faults_to_trace`` maps piece
faults onto the tracer's bar/beat coordinates. ``driver`` re-imports every name below
so callers resolve them unchanged. Pure move: the bodies are byte-for-byte the
historic ``driver`` definitions.
"""
from fractions import Fraction

from checker.piece_checker import PieceFault
from common.constants import HUMANISATION_TICKS_PER_WHOLE
from exordium.exordium_writer import _Event
from tracer import Fault


def _expand_reprises(
    events: list[_Event],
    reprises: list[tuple[int, int]],
    bar_length: Fraction,
) -> list[_Event]:
    """Realise repeats at performance time (A004). Each reprise is an
    inclusive 1-based bar range; in performance order, each is sounded
    twice, the segments laid contiguously -- so binary [(1,8),(9,16)] plays
    A A B B. The reprises must partition the piece (the periodic model's
    two halves do); an empty list returns the events unchanged (the
    through-composed models perform once)."""
    if not reprises:
        return events
    out: list[_Event] = []
    cursor: Fraction = Fraction(0)
    for start_bar, end_bar in reprises:
        seg_start: Fraction = (start_bar - 1) * bar_length
        seg_end: Fraction = end_bar * bar_length
        seg_len: Fraction = seg_end - seg_start
        segment: list[_Event] = [
            e for e in events if seg_start <= e.onset < seg_end
        ]
        for _pass in range(2):
            for e in segment:
                out.append(_Event(
                    onset=cursor + (e.onset - seg_start),
                    duration=e.duration,
                    pitch=e.pitch,
                    channel=e.channel,
                    velocity=e.velocity,
                ))
            cursor += seg_len
    return out


def _expand_reprise_labels(
    labels_by_voice: dict[int, dict[int, str]],
    reprises: list[tuple[int, int]],
    bar_length: Fraction,
) -> dict[int, dict[int, str]]:
    """Remap the articulation labels through the SAME reprise transform as
    `_expand_reprises` (A004), so a label still lines up with its note's
    post-reprise onset tick. Without this, a keyswitch-mode render of a
    reprising genre would drop the keyswitch on every repeated note (the label
    key would still point at the pre-reprise tick). Mirrors `_expand_reprises`
    note-for-note: each segment is sounded twice, the label onset (tick on the
    humanisation grid) carried by `cursor + (onset - seg_start)` and re-ticked
    exactly as the event is."""
    if not reprises:
        return labels_by_voice
    out: dict[int, dict[int, str]] = {}
    cursor: Fraction = Fraction(0)
    for start_bar, end_bar in reprises:
        seg_start: Fraction = (start_bar - 1) * bar_length
        seg_end: Fraction = end_bar * bar_length
        seg_len: Fraction = seg_end - seg_start
        for _pass in range(2):
            for voice, labels in labels_by_voice.items():
                voice_out: dict[int, str] = out.setdefault(voice, {})
                for tick, label in labels.items():
                    onset: Fraction = Fraction(tick, HUMANISATION_TICKS_PER_WHOLE)
                    if seg_start <= onset < seg_end:
                        new_onset: Fraction = cursor + (onset - seg_start)
                        new_tick: int = int(
                            new_onset * HUMANISATION_TICKS_PER_WHOLE)
                        voice_out[new_tick] = label
            cursor += seg_len
    return out


def _faults_to_trace(
    faults: list[PieceFault],
    bl: Fraction,
    metre: tuple[int, int],
) -> list[Fault]:
    beat_unit: Fraction = Fraction(1, metre[1])
    out: list[Fault] = []
    for f in faults:
        bar: int = int(f.onset / bl) + 1
        beat: float = float((f.onset % bl) / beat_unit) + 1.0
        out.append(Fault(
            bar=bar, beat=beat, category=f.kind,
            message=f"voices {f.voices}: {f.detail}",
            severity=f.severity,
        ))
    return out
