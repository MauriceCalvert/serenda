# corpus / tools

The **corpus writers** — the only tools permitted to change a corpus DB. All of them refuse
the retired `bach.db`, and none of them may touch `canonical.db`, which only the `canonical/`
pipeline writes.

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
- `bach_clean/` — the DB-IO shell left from the retired cleaning fork.

## Outputs

The legacy corpus DBs (metadata, normalisations, views), the compact per-composer DBs, the
`samples/` `.note` and `.mid` sets, and `corpus/canonical.db` via the `canonical/` chain.
