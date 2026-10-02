# Degree convention: 1-based (tonic=1). Duration convention: whole-note units.
"""The fragmentation entry renderer, split out of entry_renderer_treatments under the M008 size law.

Emits head cells sequenced downward until the window is full (treatments.yaml: head size 4, follower delayed
1/8). Only the FIRST cell sounds the row's own steps, so only it carries the row's stored alterations in the
row's mode (M3c.3, `entry.entry_alteration`); a sequenced cell keeps the local key's degrees."""
from fractions import Fraction

from common.domain import EntrySpec, GeneratedSubjectPair
from entry.entry_alteration import in_mode_alteration
from entry.entry_renderer_treatments import (
    FRAGMENT_FOLLOWER_DELAY, FRAGMENT_NOTES, FRAGMENT_SEQUENCE_SHIFT, RawByVoice, _add, _emit_line,
)


def _emit_fragmentation(
    *,
    spec: EntrySpec,
    pair: GeneratedSubjectPair,
    lead: int,
    cs_voice: int | None,
    key: str,
    start: Fraction,
    end: Fraction,
) -> RawByVoice:
    """fragmentation: head cells sequenced downward until the window is full
    (treatments.yaml: head size 4, follower delayed 1/8)."""
    raw_by_voice: RawByVoice = {}
    head_deg: list[int] = pair.subject_degrees[:FRAGMENT_NOTES]
    head_dur: list[Fraction] = pair.subject_durations[:FRAGMENT_NOTES]
    head_oct: list[int] = spec.octaves[lead][:FRAGMENT_NOTES]
    cs_head_deg: list[int] = pair.cs1_degrees[:FRAGMENT_NOTES]
    cs_head_dur: list[Fraction] = pair.cs1_durations[:FRAGMENT_NOTES]
    head_span: Fraction = sum(head_dur, Fraction(0))
    assert head_span > Fraction(0), "empty fragmentation head"
    rep: int = 0
    rep_start: Fraction = start
    while rep_start < end:
        # Finding #0010: both lines are truncated to the repetition
        # window, not the entry window -- a CS head longer than
        # head_span - delay otherwise bleeds into the next
        # repetition and breaks per-voice monophony.
        rep_end: Fraction = min(rep_start + head_span, end)
        # Only the FIRST cell sounds the row's own steps; a sequenced cell is moved off them (M3c.3).
        _add(raw_by_voice=raw_by_voice, voice=lead, line=_emit_line(
            degrees=head_deg,
            durations=head_dur,
            octaves=head_oct,
            key=key, start=rep_start, end=rep_end,
            pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
            alteration=_head_alteration(pair=pair, key=key, rep=rep, alteration=pair.subject_alteration),
        ))
        if cs_voice is not None:
            _add(raw_by_voice=raw_by_voice, voice=cs_voice, line=_emit_line(
                degrees=cs_head_deg,
                durations=cs_head_dur,
                octaves=spec.octaves[cs_voice][:FRAGMENT_NOTES],
                key=key,
                start=rep_start + FRAGMENT_FOLLOWER_DELAY, end=rep_end,
                pos_shift=FRAGMENT_SEQUENCE_SHIFT * rep,
                alteration=_head_alteration(pair=pair, key=key, rep=rep, alteration=pair.cs1_alteration),
            ))
        rep += 1
        rep_start = start + head_span * rep
    return raw_by_voice


def _head_alteration(*, pair: GeneratedSubjectPair, key: str, rep: int, alteration: list[int] | None
                     ) -> list[int] | None:
    """A fragmentation cell's stored alteration: the head's own, in the row's mode, on the first cell only."""
    if rep != 0 or alteration is None:
        return None
    return in_mode_alteration(home_key=pair.home_key, local_key=key, alteration=alteration[:FRAGMENT_NOTES])
