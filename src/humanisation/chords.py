"""Chord-gesture alignment for the humanisation layer.

A double-stop (co-onset same-voice notes -- the duetto's pseudo-third voice, bicinium_genre.md
S3.3a) is one struck gesture, but the timing stage displaces each note independently. Left alone,
the articulation gate then reads a member's displaced sibling as a zero-gap successor and shortens
it to a click. Re-uniting the members' onsets BEFORE articulation is what keeps a chord performable.
Split from engine.py (M008).
"""
from __future__ import annotations

from dataclasses import replace

from humanisation.analysis import PerfNote


def snap_chord_onsets(
    perf: list[PerfNote], base_perf: list[PerfNote],
) -> list[PerfNote]:
    """Re-align a chord's members onto their head's shaped onset, so every member is struck together.

    Grouped by the COMPOSED onset (`base_perf`), since after timing the shaped onsets have diverged.
    The head is the lowest-pitch member, the same head the checker and engraver read
    (checker.piece_checker_timeline, output.chord_group). A chordless surface has only size-1 groups,
    so `perf` is returned byte-identical -- and per-member duration/velocity (the phrase-shaped
    release and touch) are left alone, so a double-stop still voices naturally."""
    groups: dict[tuple[int, float], list[int]] = {}
    for pos, note in enumerate(perf):
        groups.setdefault((note.voice, base_perf[note.index].onset), []).append(pos)
    out: list[PerfNote] = list(perf)
    for positions in groups.values():
        if len(positions) < 2:
            continue
        head_pos: int = min(positions, key=lambda p: perf[p].pitch)
        head_onset: float = perf[head_pos].onset
        for p in positions:
            if p != head_pos:
                out[p] = replace(perf[p], onset=head_onset)
    return out
