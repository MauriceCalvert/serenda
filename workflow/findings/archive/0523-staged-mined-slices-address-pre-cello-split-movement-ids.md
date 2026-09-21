---
id: 523
slug: staged-mined-slices-address-pre-cello-split-movement-ids
severity: medium
disposition: implemented
scope: data/mined (preludes, motion_preludes, inventions, canon2v), analysis.io.mined_slice, tools/analysis
rules: [L017, E007]
blocked_by: []
---

# Staged mined slices address pre-cello-split movement ids

## Problem

The #0461 corpus rebuild (`68279342`, `canonical.db` 2026-09-17 15:36) loads the six cello suites as 42 new
movements. It renumbered every movement id from about 375 upward: the ids moved by +37. Every staged slice
under `data/mined/` was mined against the earlier corpus generation. Its ids therefore now address other
music. They are still present, so a membership check does not notice.

`analysis.io.mined_slice.slice_movements` already refuses these slices on a stamp mismatch, as designed:
"artefacts are regenerated, never repointed". Every reader that joins the slice's ids directly does not:
`args.json` `nums`/`sample`/`feats`, `detected_raw.json`, and ad-hoc measurement scripts.

## Repro

Read-only, 2026-09-17. Each staged id was looked up in the live `canonical.db` and compared with the BWV and
ordinal recorded in the slice's own `args.json` `feats`.

| slice | ids | stale (now a different BWV or ordinal) |
|---|---|---|
| preludes | 92 | 91 |
| motion_preludes | 20 | 20 |
| inventions | 15 | 10 |
| canon2v | 11 | 5 |

For example, id 1091 was BWV 861 (Prelude) and is now BWV 1019, movement 2 (Adagio). BWV 861's prelude is
now id 1128.

## Impact

- **Any re-mine or banalyse that reads these `args.json` files by id measures the wrong pieces.** That
  includes the N-voice prelude design's corpus probes (`docs/Tier3_Design/prelude_voices.md` §3). Those were
  measured before the rebuild, so their numbers stand. Their S0 ratification must select by catalogue.
- **Re-mining the `preludes` slice is not neutral.** It selects `genre: prelude`, `max_actuators: 4`, so
  after the split the cello-suite preludes (BWV 1007-1012, movement 1) enter the population. The
  engine-read artefacts mined from it would change: `cell_vocabulary`, `register_frame`, `break_grammar`,
  `figure_recipes`, and so on. Composed preludes would change with them, so a re-mine is ear-gated work.
- **The engine is not affected as it stands.** The engine-read artefacts carry values, not live ids.
  `bach_finals.json`'s `movement_id` only orders the draw walk.

## Fix sketch

Regenerate each staged slice on the current corpus generation (never repoint ids). Decide at source whether
solo-string movements belong in a keyboard prelude population: the slice's `voice_roles: keyboard_2hand`
says they do not. Add the exclusion to the slice descriptor, not to a reader. A reader that joins staged ids
without `slice_movements`' stamp check is a second, weaker authority (L017): route it through the stamp
check or through catalogue selection (`analysis.io.selection`). Hear a before/after prelude set if any
engine-read artefact changes.

## Operator ruling 2026-09-21

**EXCLUDE SOLO STRINGS; REGENERATE THE STAGED SLICES.** The six solo cello suite preludes do NOT
enter the keyboard prelude population. This is not a new decision -- the slice's own descriptor
already says `voice_roles: keyboard_2hand`, and this ruling simply makes the staged ids agree with
it.

The regenerated numbers should come out identical over the same pieces, so no composed prelude
changes and no listen is owed. If any number DOES move, that is a surprise and a hard stop: stop
and report rather than accepting it.

Until this lands, every corpus probe must select pieces by catalogue name, never by stored
movement id.

**READY FOR CODE.** This finding carries the operator's ruling and needs no further input from him before it is merged. A code session may take it end to end.

## Source fix landed, `preludes` regenerated, and one HARD STOP (2026-09-21 re-mine)

**The exclusion is in the slice descriptor, as the ruling asked.** `analysis.io.selection_source`
declares it and `Slice.admit_solo_string` (default `False`) carries it; `select_movements` refuses
every work the catalogue scores for a solo bowed string. It is stated as the catalogue's own
`tWork.scoring` (`Vl`, `Vc`), never as a list of BWV numbers: a number list would be a second
catalogue that goes stale behind the first, and a declared scoring the corpus does not carry now
THROWS rather than silently re-admitting the movements it refuses. `selection.py` was 96 statements
against an M008 cap of 80, so its genre half moved to `selection_genre.py` and both are now clean.

**BWV 1006 deliberately stays in.** The ruling names the six cello preludes; the catalogue files
BWV 1006 under section `lute` with no scoring at all, so on the corpus's own statement it is the
lute suite, not a solo violin. Calling it a solo string in a reader would be inventing a fact the
catalogue does not assert. If it is wrong it is wrong in `bach_catalogue.yaml`. With it kept, the
slice is **96 — the same 96 works as before the split**, which is what made the prediction testable.

**The prediction held for `preludes`, measured rather than argued.** The engine was run twice on the
rebuilt DB: once at 102 (`--admit-solo-string`, the committed population) and once at 96. That
decomposes every change exactly:

| control | against | what moves |
|---|---|---|
| 102 on the new DB | the committed 102 | **only BWV 873** — 6 per-id files (movement 1616), and the aggregates that count it. Every one of the other 101 movements' files is byte-identical. `gesture_grammar.yaml` and `figure_recipes.evidence.json` do not move at all. |
| 96 on the new DB | 102 on the new DB | **only the six removals** — the cello preludes' own files, and the aggregates' counts. Every remaining per-id file, 1616's included, is byte-identical. |

There is no residue: the union of the two is the whole diff. Worked examples — `figure_recipes.yaml`'s
`maj`/`min` columns move by exactly (−4, −2) for the cello preludes' own modes and then (−1, +1) for
BWV 873's flip, in every figure row; `interior_cadence.yaml` re-cases BWV 873's home-relative romans
`I`→`i`, `bIII`→`III`, `bVII`→`VII` and the pooled tables move by exactly those three tokens; the
phase-8 `sample` shift reproduces exactly by re-running `workflow_sample.spanning_sample` on the OLD
feature table minus the two cello rows that carried features.

Also regenerated and checked the same way: `interior_cadence`, `sequence_spans`, `subject_length`,
`beat_verticals`, `prelude_journey`, `break_grammar`. `prelude_journey` and `break_grammar` were the
two artefacts frozen on the 2026-08-03 stamp *because* regenerating them would have put the cello
preludes inside their own comparator — the exclusion is what unblocked them, and outside BWV 873 (and
the `movement:` ids, which is this finding's own point) **not one number moved across two rebuilds**.

### HARD STOP: `{preludes,inventions}/register_frame.yaml` is NOT regenerated

Re-mining `preludes/register_frame.yaml` moved `apex_h_log_slope` 1.019 → 0.936 and three
`seam_bounds` rows (`continuation.n` 24930 → 23468, `sequence_walk.n` 1031 → 1013, `gather.n` 1938 →
1880) while its 35-movement slice population was unchanged. Diagnosis: those fields are **not**
measured over the slice. `mine_register_frame` computes them over the CORPUS-WIDE strict-2-voice
barrable population — the artefact's own header says so (*"seam_bounds are corpus-wide (reach is
physical)"*) — which is 312 movements today, 283 after the solo-string exclusion (28 cello + BWV
1003.4 Allegro), and which the #0461 roster change moved again by loading 42 cello movements and
dropping 8 arrangements. So its corpus-wide half cannot be regenerated without moving numbers that
trace to **neither** BWV 873 **nor** the keyboard prelude population, and
`src/planner/register_frame_load` reads them LIVE at compose time. The artefact was `git checkout`-ed
back and the re-mine stopped there, per the ruling's own gate.

`tools/mine_register_common.strict_two_voice` was still fixed at source: it builds its own SQL and is
therefore a second selection authority (L017), and without the fix a re-mine would have pulled six
unaccompanied cello preludes into a keyboard register frame. `tools/mine_half_bar_clock._members`,
which read raw `movement:` ids out of `break_grammar.yaml` and joined them against the live DB with no
stamp comparison, now checks the stamp the way `mined_slice.slice_movements` does.

### Still owed, and why it is not done here

`inventions`, `duetti`, `sinfonias`, `motion_preludes` and `canon2v` are **not** regenerated, nor are
`_corpus/{chord_quality,countersubject_figures,countersubject_span,half_bar_clock}` or any
`data/mined/nvoice/` topic. The hard stop above ends the re-mine by the ruling's own terms. Two of
those carry their own question the operator has to answer first:

- `_corpus/chord_quality.yaml` is mined FROM the `preludes` staged slice and `src/planner/quality_source.py`
  reads it live for every piece. It was mined on the old 96-movement slice and holds BWV 1006 but not
  BWV 1007-1012; with the exclusion in place a re-mine would put it back on the same 96 works, and
  BWV 873's row would move from the major to the minor column. That is class (1)+(2) and looks safe,
  but it changes composed output the moment it is rewritten.
- `motion_preludes` and `canon2v` sit on the 2026-08-03 stamp and their stored ids address different
  music now. Regenerating them moves every number in them — correctly, since they are currently wrong
  — but `data/genres/prelude.yaml` reads `motion_preludes` live at compose time, so it is an ear-gated
  change and not a refresh.

## The remaining five slices and the `_corpus` tables (2026-09-21, second pass)

Operator's ruling for this pass: **continue, but HARD-STOP at each table the engine reads as a
live contract.** Regenerated against `canonical.db` @ `2026-09-21T16:14:30` (certified GREEN, read
from the main checkout, never rebuilt). Every gate below is the ruling's own: a regenerated number
may move only because (a) BWV 873 or a solo-violin movement is in that population, or (b) the
ruled solo-string exclusion removes pieces from it. Anything else stops.

### Regenerated, and what moved

| artefact | moved | cause |
|---|---|---|
| `inventions`, `duetti`, `sinfonias` (12 phases + every sibling mine) | **nothing but the corpus stamp** and the descriptor's new `admit_solo_string: false` | ids were already current; no solo string, no BWV 873 |
| `motion_preludes` (12 phases) | movement ids, actuator ids, `tier2/` in 8 of 20 | the #0461 renumbering (this finding's subject) + the 2026-09-17 Tier-2 re-interpretation |
| `canon2v` (phases 1-10a) | 5 movement ids (529-532 -> 563-566, 600 -> 634), actuator ids | the same renumbering |
| `_corpus/chord_quality.yaml` | 29 chords `major` -> `minor` rows; 94 of 95 profile ids | BWV 873 (a) |
| `_corpus/countersubject_figures.yaml` | one leap, augmented second -> third | BWV 873 (a) |
| `_corpus/peer_rhythm.yaml` | 11 movements out, 4 metre profiles | the ruled exclusion (b) |
| `_corpus/half_bar_clock.yaml`, `canon_rhythm.yaml` | movement ids only | the renumbering |
| `_corpus/canon_register.yaml`, `final_sonority.yaml` | the stamp only | — |

Three decompositions were taken against a CONTROL rather than argued:

- **`chord_quality`**: same 96 works, same 9,791 chords, same `marginal`, and **not one of the 95
  `profiles` rows moved a value**. `rows` is keyed on `tHarmony.local_key`, so adding BWV 873's own
  per-cell contribution back to `old − new` must give a non-negative implied old row everywhere and
  sum to its chord count. It does, exactly: 247.
- **`countersubject_figures`**: re-running the mine with BWV 873's OLD catalogue key (`C♯ major`)
  forced back through `CsMovementRow.key_label` reproduces the committed file exactly. The catalogue
  fix is therefore the entire cause, and it is one re-spelled leap.
- **`peer_rhythm`**: 262 -> 251 density rows; the 11 that left are every one a BWV 1002 / 1003 /
  1004 / 1007 movement, **none entered, no surviving row moved**, and only the four metres those 11
  sat in changed a bar count.

### Fixed at source

`tools/mine_peer_rhythm.py`'s population was `actuators = 2`, a second selection authority (L017)
whose own module docstring calls the population "the two-actuator CLAVIER corpus". An unaccompanied
violin or cello is ONE line whose double stops the encoding spreads across two actuators, so that
query read 11 of them as two-voice dialogues, and the #0461 split would have added 19 more. It now
ANDs in `selection_source.solo_string_clause`, imported rather than restated — the
`mine_register_common.strict_two_voice` idiom from this finding's first pass.
`tests/peer_rhythm_table_test.py` gains `check_shipped_artefact_refuses_solo_strings`, verified
falsifiable: it rejects the no-clause control (7 solo-string works present) and passes the shipped
table.

`src/analysis/device/extract_countersubject_io.py`'s emitted HEADER stated the BWV 873 catalogue
defect as live. It is fixed in the catalogue, so the header now says so and names what the fix
moved.

### HARD STOPS — still owed, and why each stopped

- **`_corpus/countersubject_span.yaml`** — `span_draw` is the counterpoint solver's live data
  contract (`src/counterpoint/span_draw.py`, whose loader refuses any other shape). Not regenerated,
  so its header's BWV 873 note stands as a description of the table as staged.
- **`_corpus/close_shape.yaml`** — corpus-WIDE population, moved by the #0461 roster change:
  `length_cdf` 433 -> 441 movements, `dominant_upper` 68 -> 71 closes. Neither BWV 873 nor the ruled
  exclusion. Same class as `register_frame.yaml`, and it moves the close of every piece.
- **`_corpus/genre_length.yaml`** — likewise: the split cello suites and the solo violin works add
  movements to nine genres (allemande 35 -> 40, courante 32 -> 37, sarabande 36 -> 41, gigue
  31 -> 35, prelude 126 -> 132), and gavotte and bourree cross the 16-movement floor into `lengths`.
  The growth may well be CORRECT — which is exactly why it is a decision, not a refresh.
- **`motion_preludes/break_grammar.yaml` and `motion_preludes/prelude_journey.yaml`** — read LIVE at
  compose time for every genre declaring `schedule_type: motion_preludes` (`prelude.yaml`,
  `toccata_prelude.yaml`) by `composition_model.device_schedule_break` and `..._spine`. They stay on
  the 2026-08-03 stamp beside their folder's now-2026-09-21 `provenance.json`; the mismatch is
  deliberate and safe, because each carries its OWN stamp and every reader of their raw `movement:`
  ids checks it (`tools/mine_half_bar_clock._members`).
- **`{preludes,inventions}/register_frame.yaml`** — unchanged from the first pass's stop.
- **`data/mined/nvoice/`** — held by the N-voice prelude workstream, not touched here.

`canon2v` also records an engine fact worth not rediscovering: phase 10's type-grammar step REFUSES
it — *"2 ground devices (D.modulate, D.trade) ... this slice is not one texture with episodes"* — so
the run fails fast at phase 10b every time. That, not an omission, is why it carries no `grammars/`,
`figure_recipes.yaml`, `cell_vocabulary.yaml` or `run.json`.

## Resolution (2026-09-21, third pass -- the id question is answered and closed)

**Every staged id that the engine or a mine can reach is current. The one artefact still
carrying pre-split ids is unreachable by any id join, proven rather than asserted.** What
remains under `data/mined/` is not stale ids -- it is corpus-WIDE tables whose populations the
#0461 roster change moved, and those are ruled decisions, carried below.

### Measured

Against `canonical.db` @ `2026-09-21T16:14:30` (certified GREEN; read read-only from the main
checkout, never rebuilt). Corpus counts confirmed independently: 1976 movements, 1507 works,
1823 files, 3,516,907 notes.

- **All six pipeline slices are CURRENT** (`preludes` 96 ids, `motion_preludes` 20,
  `inventions` 15, `sinfonias` 15, `canon2v` 11, `duetti` 4). `motion_preludes`' 20 current
  ids land 20/20 inside its own declared BWV list.
- **Only ONE staged artefact on a stale stamp carries raw movement ids**:
  `motion_preludes/break_grammar.yaml` (20 `movement:` ids, 2026-08-03). Every other
  stale-stamped artefact carries VALUES and no ids -- `{preludes,inventions}/register_frame.yaml`,
  `{preludes,inventions}/walk_panels.yaml`, `preludes/prelude_interior_cadence.yaml`,
  `motion_preludes/prelude_journey.yaml`, `sinfonias/weave_grammar.yaml`,
  `_corpus/{close_shape,genre_length,countersubject_span}.yaml`. Grepped `movement:` and
  `movement_id` across all of them: zero hits outside `break_grammar.yaml`.
- **Those 20 ids are indeed wrong, all 20.** Resolved through the full join chain
  (`tMovement -> tFile -> tWork`, NOT `vMovement`, which is preferred-only and so silently hides
  a stale id that landed on a non-preferred row): **16 now address a different WORK** -- BWV 245
  chorales, BWV 1016 / 1019 violin sonatas, BWV 815 / 830 / 831 dances, BWV 606 / 645 chorales,
  BWV 882 / 907 / 912 -- and the remaining 4 address a NON-PREFERRED row of the right work
  (BWV 861, 846, 856, 851), which the slice would never have selected. The finding's worked
  example reproduces exactly: staged id 1091 ("G minor, 4/4, 19 bars" = BWV 861) is now
  BWV 1019 ordinal 2, and BWV 861's prelude is now id 1128.
- **No live path joins those ids.** Its two readers were read end to end:
  `planner.break_grammar_vocabulary.load_break_grammar` -- the COMPOSE-time reader, via
  `composition_model.device_schedule_break` -- keys members by the `work` label (`"BWV 860"`)
  and reads `bars` / `contract` / `events` only; it never touches `movement:`.
  `tools/mine_half_bar_clock._members` does read the ids and stamp-checks first, so it refuses
  today. Every `tools/mine_*.py` that joins a slice population goes through
  `mined_slice.slice_movements`; `tools/nvoice_device_labels.py` cross-checks `args.json` feats
  and `detected_raw.json` against `provenance.json`. The L017 sweep is therefore clean: no
  second, weaker authority survives.

### The premise "movement ids do not survive a rebuild" is REFUTED, and the docs said it in four places

A rebuild does not move ids; a **ROSTER** change does. Measured both directions:

| change | effect | evidence |
|---|---|---|
| ROSTER change (2026-08-03 -> 2026-09-17 cello split, +42 movements) | every id above ~375 moved by +37 | the 20 `break_grammar.yaml` ids above, 20/20 wrong |
| SAME-ROSTER rebuild (2026-09-17 -> 2026-09-21; 1823 files byte-identical) | **no id moved** | **598 of 598** staged ids re-select to the SAME id: all 592 across the twelve `nvoice/` topics (re-running each topic's own `(catalog, number, ordinal)` selection -- the query `cello_preludes/provenance.json` records for itself), plus `cello_preludes`' six (BWV 1007-1012) and its BWV 1006 comparator, id 770, which the independently-staged 2026-09-21 `preludes` slice also gives |

Consequence that matters right now: **`cello_preludes/` and all twelve `nvoice/` topics read
STALE against today's DB while their ids are in fact correct.** A session acting on stamp
evidence alone would re-mine the live N-voice workstream's corpus half to change nothing. The
gate is still right to refuse them -- a stamp cannot tell the two events apart -- but it must
not be read as proof the ids moved. Corrected in `analysis.io.mined_slice`'s assertion message,
`analysis.io.corpus_provenance`'s identity docstring (keeping `ran_at` in the identity, and
saying why that conservatism is deliberate), `src/analysis/io/_readme.md`, and
`data/mined/_readme.md`, which now carries the table above so the measurement need not be redone.

**The gate was NOT relaxed.** No behaviour changed: assertion messages and docstrings only.

### `countersubject_span.yaml`: header corrected, not one datum touched

It is both hard-stopped and stale, and that is resolvable without picking a side. Its header
read as a present-tense claim that BWV 873's catalogue key says major for a minor fugue -- false
since the catalogue was fixed at source. The DATA legitimately still reads the old key. So the
header now states that the catalogue is correct as of 2026-09-21, that THIS STAGED TABLE
predates the fix and is deliberately not regenerated (`span_draw` is the counterpoint solver's
live data contract), and the bound: a span or a leap is a letter count, so no value can move by
more than a letter at a chromatic tone. Fixed in `tools/mine_countersubject_span.py`'s emitter
too, so a future regeneration writes a header that is true, and in `_corpus/_readme.md`, which
described the header in words it no longer uses.

`sinfonias/weave_grammar.yaml` was missing from `data/mined/_readme.md`'s enumeration of
artefacts deliberately left on an older stamp -- it spells its stamp `corpus_stamp:` rather than
`corpus:`, so a sweep that greps the latter misses it. It is values-only but READ LIVE at compose
time (`src/weave/weave_support.GRAMMAR_PATH`), so it belongs in that list and is now in it.

### Still owed -- operator decisions, NOT code, and NOT id staleness

Every one is a corpus-WIDE population moved by the #0461 roster change, i.e. neither BWV 873 nor
the ruled solo-string exclusion. Each changes composed output the moment it is rewritten, so each
is a ruling plus an ear, not a refresh. Recorded here rather than filed (the operator approves
every finding):

- `{preludes,inventions}/register_frame.yaml` -- `seam_bounds` / `apex_h_log_slope` are measured
  corpus-wide; `planner.register_frame_load` reads them live.
- `_corpus/close_shape.yaml` -- `length_cdf` 433 -> 441 movements, `dominant_upper` 68 -> 71.
- `_corpus/genre_length.yaml` -- nine genres gain movements; gavotte and bourree cross the
  16-movement floor into `lengths`.
- `_corpus/countersubject_span.yaml` -- the solver's live data contract (header now correct).
- `motion_preludes/{break_grammar,prelude_journey}.yaml` -- read live at compose time; the
  2026-08-03 stamp is deliberate and now proven safe (above).
- `sinfonias/weave_grammar.yaml` -- same class, newly named.
- `data/mined/nvoice/` and `cello_preludes/` -- stamp-stale, **ids verified correct**; re-stamping
  them is the N-voice / R10 workstreams' call, and is cosmetic as far as the ids go.
- The refuted "ids do not survive a rebuild" wording also survives in `selection.py`,
  `selection_source.py`, `workflow_args.py`, `src/analysis/_readme.md`,
  `tools/analysis/analysis_engine.py` (x3) and five `docs/Tier3_Design/` documents, including
  `canonical_corpus_spec.md` S13. S13 is NORMATIVE -- "ids do not survive" is a design contract
  there, and softening it to a measurement needs a ruling, so none of those were touched.

Nothing here is ear-gated: no artefact datum and no engine-read value changed.
