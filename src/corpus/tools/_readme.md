# corpus / tools

The **corpus writers** — the only tools permitted to change a corpus DB. All of them refuse
the retired `bach.db`, and none of them may touch `canonical.db`, which only the `canonical/`
pipeline writes.

**Source preparation (the MIDI files the canonical build reads; no DB is touched)**

- `suite_split.py` — cut one movement out of a whole-suite MIDI source as a source file of its
  own: state in force restated at tick 0, bar 1 padded before an upbeat, a note across a cut
  refused (#0461).
- `suite_split_repair.py` — the two repairs a movement may carry over its raw source events
  (#0474): a **seam** moving a repeated section's entry back onto the previous section's bar
  grid (a note sounding across it keeps its onset and is truncated to the seam), and a
  **dropped metre**, a time signature the source states and its music never takes.
- `suite_split_table.py` — read and validate `cello_suite_split.yaml`, the 42-movement cut table
  for the six cello suites (segments, upbeats, repairs). CLI: `tools/corpus/split_suite_sources_cli.py`.

**Corpus prep (legacy-schema DBs)**

- `setmetadata.py` — set inferred key, optimal transposition and polyphony metadata.
- `corpus_normalise.py` — the normalisations applied during that prep.
- `ensure_vpiece.py` — sweep the canonical `vNote` + `vPiece` views onto every legacy DB.
- `build_baroque.py` — extract Bach's contemporaries from `all.db` into compact opening DBs.
- `build_mini.py` — a tiny test corpus: N random pieces, first M notes of each.

**Sample generation and format**

- `build_samples.py` — generate the per-piece `.note` (and `.mid`) samples, grouped by
  composer. This is the reference reader worth reading before writing any query code.
- `note_format.py` — the `.note` serialisation: header lines plus the note-per-row CSV.
- `note_to_midi.py` — the `.note` -> `.mid` conversion (its CLI is
  `tools/corpus/note_to_midi_cli.py`; the reverse direction moved wholesale to
  `tools/corpus/midi_to_note.py`, being a pure entry point).

Under A010 none of these is runnable in place: each one's CLI is a `tools/corpus/*_cli.py`
script that imports it, and `build_canonical.cmd` (also in `tools/corpus/`) drives the chain.

**Sub-packages**

- `canonical/` — the canonical Bach corpus build.

## Outputs

The legacy corpus DBs (metadata, normalisations, views), the compact per-composer DBs, the
`samples/` `.note` and `.mid` sets, and `corpus/canonical.db` via the `canonical/` chain.
