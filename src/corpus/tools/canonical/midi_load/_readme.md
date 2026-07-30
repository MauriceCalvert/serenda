# corpus / tools / canonical / midi_load

**Phase 0 of the canonical build** — the pure import of MIDI sources into `canonical.db`.
Everything a later phase derives starts from the rows produced here, so this layer takes no
opinions: it records what the file says.

- `source_reader.py` — the mido edge: one file → a `SourceParse` (the imperative shell).
- `chunk_parse.py` — one walk over one chunk's messages → `ChunkRows`, pure.
- `chunk_accumulate.py` — message dispatch as a table, not an if-chain.
- `note_pairing.py` — per-chunk note-on/note-off pairing.
- `event_kinds.py` — the open roster of `tEvent` classifications.
- `load_rows.py` — the row value-objects the loader emits.
- `load_writer.py` — insert a `SourceParse` into the DB (the write edge).
- `load_source.py` — the phase entry point.

## Outputs

The phase-0 tables of `canonical.db`: the source, its chunks, its events and its paired raw
notes with integer onset and release ticks — the given facts every later phase reads.
