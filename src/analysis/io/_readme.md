# analysis / io

The harness's **read edge** — the only place analysis code touches a corpus DB. Everything
above this folder works on the harness's own `Piece` / `Row` types and never writes SQL.

- `corpus_reader.py` — the one analysis-grade corpus reader (legacy schema: `tPiece`,
  `tTrack`, `tNote`, `tMeta`, surfaced through `vPiece`; order a piece's notes by `rawOffset`).
- `canonical_reader.py` — the same job against the canonical Bach corpus, whose unit is the
  **movement** and whose notes come from `tNote JOIN tTrack` inside the encoding's half-open
  tick window, ordered by `onset_tick`.
- `worksets.py` — work-set selection: which pieces of which DB a named slice contains,
  including the work-set dedup the feature pass relies on.

## Outputs

No files. It yields loaded `Piece` / `Row` objects and the resolved piece lists for a
work-set.
