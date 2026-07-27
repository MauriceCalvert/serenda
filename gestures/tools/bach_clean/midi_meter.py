"""Read authoritative time signatures + the movement name from a source MIDI file (mido).

The corpus DB lost the per-change metre -- the upstream extractor kept only the FIRST time
signature (#0189) -- and mislabels suite movements as ``suite`` (#0192). Both are recoverable
from the original MIDI: its time-signature meta events (with tick positions) and its
track-name meta event (which carries ``<Allemande>`` etc.). Onsets are returned in WHOLE
NOTES to match the DB ``Offset`` axis: ``tick / (ticks_per_beat * 4)`` (a whole note is 4
quarters; ``ticks_per_beat`` is ticks per quarter). Pure read; the caller handles a
missing/malformed file (external data is faulty, CLAUDE.md).
"""
from __future__ import annotations

import re

import mido

_MOVEMENT = re.compile(r"<([^>]+)>")


def time_signatures(path: str) -> list[tuple[float, int, int]]:
    """Sorted-unique ``(onset_whole_notes, numerator, denominator)`` changes in the MIDI."""
    mf = mido.MidiFile(path)
    ppq = mf.ticks_per_beat
    assert ppq and ppq > 0, f"{path}: bad ticks_per_beat {ppq}"
    out: set[tuple[float, int, int]] = set()
    for track in mf.tracks:
        tick = 0
        for msg in track:
            tick += msg.time
            if msg.type == "time_signature":
                out.add((round(tick / (ppq * 4), 6), int(msg.numerator), int(msg.denominator)))
    return sorted(out)


def movement(path: str) -> str | None:
    """The ``<...>`` movement name from the MIDI's track name, or None if absent."""
    mf = mido.MidiFile(path)
    for track in mf.tracks:
        for msg in track:
            if msg.type == "track_name":
                m = _MOVEMENT.search(msg.name)
                if m is not None:
                    return m.group(1).strip()
    return None
