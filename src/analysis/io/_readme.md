# analysis / io

The harness's **read edge** — the only place analysis code touches a corpus DB. Everything
above this folder works on the harness's own `Piece` / `Row` types and never writes SQL.

- `corpus_reader.py` — the one analysis-grade corpus reader (legacy schema: `tPiece`,
  `tTrack`, `tNote`, `tMeta`, surfaced through `vPiece`; order a piece's notes by `rawOffset`).
- `canonical_reader.py` — the same job against the canonical Bach corpus, whose unit is the
  **movement** and whose notes come from `tNote JOIN tTrack` inside the encoding's half-open
  tick window, ordered by `onset_tick`.
- `selection.py` — which canonical movements a slice contains, addressed by CATALOGUE
  (`BWV 846`), never by row id — ids are reassigned by every rebuild. Replaces the deleted
  `worksets.py`; its dedup tiebreak is gone rather than repointed, because `vMovement`
  already exposes one canonical encoding per movement.
- `reader.py` — `load_any`: the one place that chooses between the two readers, from the
  DB's schema rather than a caller's flag.
- `corpus_key.py` — `stated_key`: the movement's home key as the CORPUS states it, catalogue
  (Tier 1) before detected opening area (Tier 2), `None` where it states none. The ONE
  precedence, read by the gesture region and the DETECT pass alike (#0232): a guessed tonic
  rotates every gesture histogram and re-spells every degree token in a decorated piece.
- `provenance.py` — corpus identity: the schema probe (`is_canonical_schema`) and the
  `CorpusStamp` an artefact carries to say which corpus generation its ids address.
- `membership.py` — the id-carrying-artefact gate: right corpus first
  (`assert_same_corpus`), then membership (`assert_pieces_present`). Movement ids do not
  survive a rebuild, so identity has to be checked before absence — a stale id is
  *present* in the new corpus, just pointing at something else.

## Outputs

No files. It yields loaded `Piece` / `Row` objects and the resolved piece lists for a
work-set.
