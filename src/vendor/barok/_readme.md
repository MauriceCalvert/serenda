# vendor / barok

The **inherited *barok* codebase** — the predecessor project this one grew out of, vendored
whole. It supplies the corpus DB access and the pattern-analysis machinery the corpus tooling
still relies on.

- `datalayer/` — the ORM-ish layer over a corpus DB: pieces, tracks, notes, chords, composers,
  instruments and metadata.
- `diatonic/` — the diatonic analysis package: key segmentation, pattern discovery (SIATEC,
  Sequitur) and vocabulary building.
- `utility/` — a general library: MIDI read/write, quantisation, metre and melody inference,
  pitch-class and interval helpers, note playback and score display.

Read-only. Where this project needed different semantics — most visibly in how a note's
duration is derived — it built its own reader rather than changing these.

## Outputs

None of its own; it is a library the corpus tooling calls.
