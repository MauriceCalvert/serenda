# analysis / io

The harness's **read edge** — the only place analysis code touches a corpus DB. Everything
above this folder works on the harness's own `Piece` / `Row` types and never writes SQL.

- `corpus_reader.py` — the one analysis-grade corpus reader (legacy schema: `tPiece`,
  `tTrack`, `tNote`, `tMeta`, surfaced through `vPiece`; order a piece's notes by `rawOffset`).
- `canonical_reader.py` — the same job against the canonical Bach corpus, whose unit is the
  **movement** and whose note membership is the FOREIGN KEY `tNote.actuator ->
  tActuator.movement` (E3), ordered by the GIVEN `onset_tick`. **The half-open tick window
  is gone** — it was a range predicate standing in for a key, and every consumer
  reimplemented it. This paragraph described that window until #0262, and the record of what
  a reader following it costs is in the tree: `device/deco_context.py` says the module
  "called `load_piece` directly … so the WHOLE device leg crashed on the live Bach corpus".
  A movement the corpus could not BAR is refused here, not coerced.
- `canonical_grid.py` — the movement's bar/beat/offset grid, derived from the given ticks
  through the corpus's OWN metre helpers. The stamped `rawOffset`/`bar`/`beat` columns are
  anchored on the first NOTE rather than on the notated start, so a movement opening on a
  rest carries a rotated grid (#0225); this derives instead of repairing (D008).
- `canonical_stream.py` — the actuator streams of a canonical movement, read in bulk for
  the legs that want every movement at once rather than one at a time.
- `barring.py` — which movements the corpus could BAR, served as a QUERY. The reader refuses
  an unbarred movement with a diagnosis; `partition_barrable` gives a driver the predicate
  to split a slice on, so the refusal is met once and reported rather than one movement at a
  time.
- `stream_window.py` — the same shape for the treble/bass split (#0256): how many streams a
  movement's OPENING WINDOW holds, and the partition a driver applies so a single-stream
  movement is dropped-and-reported instead of aborting the slice.
- `note_reader.py` / `note_metre.py` — the `.note` text route: parsing a committed sample
  back into `Row`s, and reading its header metre.
- `ornament_collapse.py` — collapsing a written-out ornament to the note it decorates, so a
  figure miner does not read a mordent as four melodic events.
- `selection.py` — which canonical movements a slice contains, addressed by CATALOGUE
  (`BWV 846`), never by row id — a change to the corpus ROSTER reassigns them. It replaces the six
  deleted work-set descriptors, whose dedup tiebreak is gone rather than repointed because
  `vMovement` already exposes one canonical encoding per movement. `--genre` and
  `--work-genre` address a FAMILY, and both are catalogue-authored: nothing here infers a
  genre from a title. `--max-actuators` caps the movement's actuator count (0 = uncapped):
  the analysis reads a strict 2-voice slice, and a genre slice like the preludes otherwise drags in
  5-7-actuator organ works the splitter cannot honestly read. `--admit-solo-string` is the same
  argument at the other end of the corpus, opt-IN so that forgetting it is safe.
- `selection_genre.py` - the GENRE half of `selection.py`, split out for M008: the vocabulary a
  corpus carries (`genre_vocabulary`), how much of it is labelled (`genre_coverage`), a named
  genre resolved to the catalogue's own spelling (`resolve_genre`), and the LOWER-BOUND note a
  genre slice must announce (`coverage_note`). `selection.py` re-exports all four, so no importer
  moved.
- `selection_source.py` - which SOURCES a slice admits, the descriptor half that is about the
  instrument rather than the catalogue address or the texture. One question: a SOLO BOWED STRING
  is not a keyboard source, so `solo_string_clause` keeps `Vl`/`Vc` works out of every slice that
  does not ask for them (operator ruling 2026-09-21, #0523). The exclusion is the catalogue's own
  `tWork.scoring`, never a list of BWV numbers, and a declared scoring the corpus does not carry
  THROWS rather than silently re-admitting the movements it refuses.
- `paths.py` — `mined_dir`: where a slice's data lives, `data/mined/<slice>/`. Committed,
  and the ONE home for everything the analysis pipeline reads and writes (operator ruling
  2026-08-02) — `src/analysis/` holds no data that changes at each mining run. Its own
  module rather than another function in `selection.py`, which was past the M008 statement cap
  until the #0523 work split its genre and source halves out; it replaces four callers that each computed this path, three of them
  inside the installed package as `analysis.__file__ / "runs"`.
- `mined_slice.py` — the other way to name a population: `slice_movements` reads back the
  movement ids a mining run STAGED in `data/mined/<slice>/provenance.json`, with the slice's
  corpus stamp checked against the DB's before a single id is used. Where `selection.py`
  resolves a slice from the catalogue against the corpus in front of it, this reads a record
  of something that already happened — and a record whose ids were assigned by an earlier
  build addresses different music through ids that are all still present, which is why the
  stamp gate is not optional.
- `reader.py` — `load_any`: the one place that chooses between the two readers, from the
  DB's schema rather than a caller's flag.
- `corpus_key.py` — `stated_key`: the movement's home key as the CORPUS states it, catalogue
  (Tier 1) before detected opening area (Tier 2), `None` where it states none. The ONE
  precedence, read by the gesture region and the DETECT pass alike (#0232): a guessed tonic
  rotates every gesture histogram and re-spells every degree token in a decorated piece.
- `movement_genre.py` — `movement_genres`: every given canonical movement's catalogue genre in
  one read, `''` where the catalogue withholds one. The gesture floor groups Bach's two-voice
  region by it to measure how far he separates from himself; `selection.py` answers the
  inverse question (which movements one genre holds) and refuses an empty genre.
- `corpus_provenance.py` — corpus identity: the schema probe (`is_canonical_schema`) and the
  `CorpusStamp` an artefact carries to say which corpus generation its ids address.
- `membership.py` — the id-carrying-artefact gate: right corpus first
  (`assert_same_corpus`), then membership (`assert_pieces_present`). A movement id can be
  reassigned under an artefact, so identity has to be checked before absence — a stale id is
  *present* in the new corpus, just pointing at something else. What reassigns one is a
  ROSTER change, not the rebuild as such: measured over #0523, the 2026-09-17 cello split
  moved every id above ~375 by +37, while the 2026-09-21 same-roster rebuild moved none of
  the 598 staged ids checked. The stamp refuses both, deliberately — it cannot tell them
  apart — so a mismatch means *check the roster*, never *the ids certainly moved*.

- `tool_args.py` — the mining tools' shared argv reader. Four `tools/mine_*.py` hand-rolled
  the same `_flag`; this is it, with the optional-flag and switch variants. No `argparse`: a
  mine must refuse a missing required argument with a message naming its own usage (L021),
  where argparse would exit from inside a library call.
- `mined_report.py` — the head and the scalar spelling every mined artefact shares: the
  REPO-RELATIVE path (three emitters embedded the writing checkout's absolute path, which is
  why committed artefacts name a directory that exists on no machine here), the purpose, the
  regenerate line, the corpus stamp, the population and the caveats. It escapes nothing by
  design, so a value it cannot spell is refused rather than mangled.
- `movement_voices.py` — one movement as its VOICES on the exact grid, plus the metre they
  are measured in and each actuator's MIDI ordinal. A voice here is an ACTUATOR, the corpus's
  given read unit. A metre change is a REFUSAL TOKEN the caller counts, not an exception:
  a movement with no single bar length is counted out of its population by name.

## Outputs

No files. It yields loaded `Piece` / `Row` objects, the resolved movement list for a slice,
and the two partitions a driver needs to report what a slice could not analyse.
