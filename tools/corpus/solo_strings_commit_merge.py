"""One instrument, one actuator: a solo-string source's streams merged into one sounding line.

Part of `tools/corpus/solo_strings_commit.py` (violin_prelude.md S5.1 "Merge"; operator ruling
2026-09-23: each work merged to ONE actuator). The sequencers spread one violin over several
(track, channel) streams -- strands of one line, chord members of a multi-stop -- and the build reads
each stream as an actuator. The merge is the union onto the committed file's one stream, and it
settles the two places where a union is not yet one sounding line, recording each:

- a UNISON TWIN (two streams strike the same pitch at the same tick, the text's two-voice unison)
  sounds once: the longer gate and the louder velocity are kept, the doubling is recorded;
- a SAME-PITCH OVERLAP (a pitch struck while it still sounds) is cut at the later onset, since one
  MIDI channel cannot hold the same key twice.
"""
from __future__ import annotations

import dataclasses
from collections import defaultdict

from solo_strings_audit_midi import SourceNote
from solo_strings_audit_names import pitch_name

COMMITTED_STREAM: tuple[int, int] = (1, 0)    # track 1 (after the conductor track), channel 0


def _pitch_line(row: list[SourceNote]) -> tuple[list[SourceNote], list[dict], list[dict]]:
    """One pitch's notes in onset order, twins collapsed and overlaps cut."""
    kept: list[SourceNote] = []
    twins, cuts = [], []
    for note in row:
        prev = kept[-1] if kept else None
        if prev is not None and note.onset == prev.onset:
            twins.append({"tick": note.onset, "pitch": pitch_name(note.pitch),
                          "streams": [list(prev.stream), list(note.stream)]})
            kept[-1] = dataclasses.replace(prev, release=max(prev.release, note.release),
                                           velocity=max(prev.velocity, note.velocity))
            continue
        if prev is not None and note.onset < prev.release:
            cuts.append({"tick": note.onset, "pitch": pitch_name(note.pitch),
                         "cut_ticks": prev.release - note.onset})
            kept[-1] = dataclasses.replace(prev, release=note.onset)
        kept.append(note)
    return kept, twins, cuts


def merge_streams(notes: list[SourceNote]) -> tuple[tuple[SourceNote, ...], dict]:
    """(the merged line on the committed stream, ordered by onset and pitch; what the merge settled)."""
    by_pitch: dict[int, list[SourceNote]] = defaultdict(list)
    for note in sorted(notes, key=lambda n: (n.onset, n.stream, n.release)):
        by_pitch[note.pitch].append(note)
    merged, twins, cuts = [], [], []
    for pitch in sorted(by_pitch):
        line, pitch_twins, pitch_cuts = _pitch_line(by_pitch[pitch])
        merged += line
        twins += pitch_twins
        cuts += pitch_cuts
    streams: dict[str, int] = defaultdict(int)
    for note in notes:
        streams[f"track {note.stream[0]} channel {note.stream[1]}"] += 1
    one = tuple(sorted((dataclasses.replace(n, stream=COMMITTED_STREAM) for n in merged),
                       key=lambda n: (n.onset, n.pitch)))
    return one, {"streams_in": dict(sorted(streams.items())), "notes_in": len(notes), "notes_out": len(one),
                 "unison_twins": sorted(twins, key=lambda t: t["tick"]),
                 "same_pitch_overlaps_cut": sorted(cuts, key=lambda t: t["tick"])}
