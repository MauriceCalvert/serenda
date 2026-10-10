"""Chord-gesture alignment for the humanisation layer.

A double-stop (co-onset same-voice notes -- the duetto's pseudo-third voice, duetto_genre.md
S3.3a) is one struck gesture, but the timing stage displaces each note independently. Left alone,
the articulation gate then reads a member's displaced sibling as a zero-gap successor and shortens
it to a click. Re-uniting the members' onsets BEFORE articulation is what keeps a chord performable.
Split from engine.py (M008).

NO-OP ON THE COMPOSE PATH since G3d (design S7.4): the replay seam (`driver_sidecar`) humanises
each voice's LINE only and performs every chord member as its line note
(`humanisation.grip_perform`), so the humaniser never receives a co-onset group there. It stays for
`tools/humanise_midi.py`, whose bare `.mid` returns a chord as unmarked siblings with no line
named: there the head is the lowest member, so an RH grip (its line on top) is timed by its lowest
note -- a documented limitation of humanising a bare `.mid`.
"""
from __future__ import annotations

from dataclasses import replace

from humanisation.analysis import PerfNote


def snap_chord_onsets(
    perf: list[PerfNote], base_perf: list[PerfNote],
) -> list[PerfNote]:
    """Re-align a chord's members onto their head's shaped onset, so every member is struck together.

    Grouped by the COMPOSED onset (`base_perf`), since after timing the shaped onsets have diverged.
    The head is the lowest-pitch member: the line rule's reading of an UNMARKED group (theory.voice_line)
    and the engraver's anchor (output.chord_group) -- right for a bare `.mid`, whose chords carry no
    marker. It is NOT the line of a marked grip (an RH grip's line is its top member); on the compose
    path the replay seam performs those (module docstring). A chordless surface has only size-1 groups,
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
