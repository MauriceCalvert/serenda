"""One walk over one chunk's messages -> ChunkRows (pure; SPEC section 8 clauses 1-8).

The per-message routing is a table in chunk_accumulate (A001); this module owns the
walk, the chunk bound and the assembly. The chunk's end is its end_of_track event's
absolute tick; a chunk lacking end_of_track (tolerated by readers) uses its last
event's tick (SPEC section 8 clause 5). tTrack.name is the FIRST track_name event's text
as a convenience copy -- every track_name event ALSO lands in tEvent, so nothing is
first-wins-lost.

tTrack.junk_reason for a soundless chunk (SPEC section 5 founding cases, made mechanical):
'meta_only' when every content message is meta (the conductor / sequencer-template
case), else 'no_notes' -- which also covers a chunk carrying only channel traffic
(CC, program changes) that never sounds.
"""
from __future__ import annotations

import mido

from corpus.tools.canonical.midi_load.chunk_accumulate import ChunkAccumulator
from corpus.tools.canonical.midi_load.load_rows import ChunkRows


def parse_chunk(*, number: int, track: mido.MidiTrack) -> ChunkRows:
    acc = ChunkAccumulator(number=number)
    tick, last_tick = 0, 0
    n_meta_content, n_other_content = 0, 0
    for seq, msg in enumerate(track):
        tick += msg.time
        last_tick = tick
        if str(msg.type) != "end_of_track":
            n_meta_content += int(msg.is_meta)
            n_other_content += int(not msg.is_meta)
        acc.feed(seq=seq, tick=tick, msg=msg)
    end_tick = acc.eot_tick if acc.eot_tick is not None else last_tick
    acc.pairer.finish(end_tick=end_tick)
    events = tuple(sorted(acc.events + acc.pairer.orphans, key=lambda e: e.seq))
    junk = _chunk_junk(n_notes=len(acc.pairer.notes), n_meta=n_meta_content,
                       n_other=n_other_content)
    return ChunkRows(number=number, name=acc.name, junk_reason=junk,
                     end_tick=end_tick, notes=tuple(acc.pairer.notes),
                     tempos=tuple(acc.tempos), time_sigs=tuple(acc.time_sigs),
                     key_sigs=tuple(acc.key_sigs), events=events)


def _chunk_junk(*, n_notes: int, n_meta: int, n_other: int) -> str | None:
    if n_notes > 0:
        return None
    return "meta_only" if n_meta > 0 and n_other == 0 else "no_notes"
