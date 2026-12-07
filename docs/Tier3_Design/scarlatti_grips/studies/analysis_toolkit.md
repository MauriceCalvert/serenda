# Analysing scarlatti.db: the reusable code

A reference to read before starting any corpus study on the Scarlatti database. All paths are relative to the worktree
root unless absolute. Every line number below was checked against the source on 2026-10-10 (worktree
`serenda-wt\scarlatti-g3d2`, commit `980181399`), and every database count was queried read-only from the live DB on
the same day; the line numbers of `tools/research/mine_keyboard_texture.py` and `tools/research/grip_scan.py`
were re-checked on 2026-12-07, and S7's gaps 2-3 restated then. Line numbers drift: re-check before citing.

## 0. Running a study

- **Where the database is.** `D:/projects/serenda/corpus/scarlatti.db`. A worktree's own `corpus/` does **not** hold
  it; tools defaulting to `_REPO/corpus/scarlatti.db` (e.g. `tools/research/mine_keyboard_texture.py:158`) need `--db`.
- **Opening it.** Read-only, as every existing study does: `sqlite3.connect("file:<path>?mode=ro", uri=True)`.
- **Interpreter.** `.venv\Scripts\python.exe` (editable install: `import analysis...`, `corpus...`, `common...` work
  without `PYTHONPATH`; `pyproject.toml:1-15`).
- **What is installed.** numpy 2.4.2, scipy 1.18.1 (via pyloudnorm, `pyproject.toml:35`), pandas. No sklearn,
  statsmodels, lightgbm.
- **Package rules.** `src/analysis/` is library-only (`src/analysis/_readme.md`); entry points belong in `tools/`.
- **Stale-layer gate.** `analysis.io.corpus_provenance.require_current_interpret`
  (`src/analysis/io/corpus_provenance.py:70`) refuses a Tier-2 layer older than the code (current stamp
  `interpret 3.2.0`). `tools/research/mine_binary_plan.py` notes it does not apply to `tScoreChord` (given facts).

## 1. The database

### 1.1 Shape (live counts)

- **Movements and staves.** 69 movements, one per sonata, all `preferred = 1`, catalogue `K`. Each has exactly 2
  `tActuator` rows (138). `tActuator.ordinal` is MIDI order, **not register**; the upper staff is the actuator with the
  higher `avg(midiNote)` (W1-08 checked it against DCML staff 1: exact).
- **Ticks.** Every `tFile.ppq` is 1440 (a whole note = 5760 ticks); `tMovement.origin_tick` is 0 for all 69, so a
  whole-note offset is `onset_tick / 5760`.
- **Header metres** (`tMovement.time_num/time_den`): 3/8 x23, 4/4 x17, 2/4 x10, 3/4 x9, 12/8 x5, 2/2 x4, 6/8 x1.
- **Metre changes.** `tMovementMetre`, 9 rows in three movements: movement 24 = K31 (2/4 -> 3/4 -> 2/4), 26 = K33
  (3/8 <-> 4/4), 39 = K51 (4/4 <-> 2/4). Earlier studies skipped them (66 movements, 22 in 3/8), except W2-01, which
  split them at their change ticks. W1-07's "K24, K26, K39" are movement IDs, not K numbers.
- **Bar and beat.** `tNote.bar` / `tNote.beat` are non-null for every note, metre-change movements included (computed
  through the `MetreMap`, S2.2). `beat` is 1-based in denominator units (1.25 in 3/8 = a 16th after the downbeat).
  Repeats are written once, not unfolded.
- **Duration.** `Duration` is the inter-onset interval in whole notes; `durationDoubt = 1` on 3,932 of 63,979 notes
  (held notes whose IOI is truncated; `vNoteStrict` returns NULL for them). The gate `release_tick - onset_tick`
  equals the notated length (W2-01). **For length, read the gate, not `Duration`.** `tNoteReleaseDoubt`: 317 rows,
  all `overlap_truncated`.
- **Hygiene.** `tNoteJunk` is empty (readers still left-join it). 215 notes have `release_tick <= onset_tick`: exactly
  the same-pitch duplicates at one onset on one staff; readers drop them with `release_tick > onset_tick`
  (`tools/research/mine_keyboard_texture.py:85`). No ornaments or grace notes (dropped at load).

### 1.2 Expert DCML facts (given at load, not derived; hand-verified by the annotators)

Written by `src/corpus/tools/canonical/score_annotation_load.py` (`score_facts` :55 parses the MIDI text events
prefixed `dcml:`; `write_score_facts` :75). Schema: `src/corpus/tools/canonical/canonical_schema.py:270-307`.

| Table | Rows | Holds |
|---|---|---|
| `tScoreMeasure` | 5,600 | `(movement, part, mc, at_tick, next)`; `next` a comma list of successor mc (-1 ends). Gaps exist (W3-01: K62 mc 108 -> 109 skips bars 109-111): not for bar windows. |
| `tScoreChord` | 12,283 (all 69) | `at_tick, seq, key_pc, key_minor` (local key, absolute pc), `root_pc, bass_pc, chord_type` (M, m, o, +, Mm7, mm7, MM7, mM7, o7, %7, It), `label` (the raw DCML text: global-key prefix `d.`/`G.`, local-key change `iv.`, applied `/V`, changes `(+9)`/`(64)`, phrase braces). Several rows can share a tick, ordered by `seq`. |
| `tScoreMark` | 2,385 | `kind` `cadence` (PAC 358, HC 250, IAC 149, DC 31, EC 21) or `phrase` (`{` 577, `}` 581, `}{` 418); each with its local key and source label (e.g. `V\|HC}`). 197 phrase marks sit at ticks with no `tScoreChord` row. |

### 1.3 Tier 2 transcribed from the expert labels (`method = 'dcml'`, confidence 1.0)

Written by `src/corpus/tools/canonical/interpret_score_labels.py`; schema `interpret_schema.py:43-110`.

- **`tHarmony`** (11,012): `harmony_rows` :92 -- each label holds until the next, identical consecutive chords
  merged. `onset`, `span` floats in whole notes; `quality` in the corpus vocabulary (major, minor, diminished, dom7,
  minor7, major7, halfdim7, dim7, minmaj7, augmented, italian6); `inversion` 0-3; `function` tonic 4,248, dominant
  3,668, predominant 2,430, other 583, tonicisation 83 (rules: `interpret_chords.function`; no roman numerals). 1,271
  `tScoreChord` rows have no `tHarmony` onset of their own (merging, `seq` > 0).
- **`tCadence`** (809, one per cadence mark): `cadence_rows` :115; `bar, onset, type, strength, is_final, key`;
  DC -> `deceptive`, EC -> `evaded`, PC -> `plagal`.
- **`tKeyArea`** (260): `key_areas` :76 -- a run of labels in one local key, `bar_lo..bar_hi`.

### 1.4 Tier 2 heuristics (not expert; use with care)

- **`tSection`** (207): `degree-arrival`, confidence 0.4; phases exordium / body / conclusion, `kind` a key or
  `modulating` (`interpret_section.py:33`).
- **`tTheme`** (950): `head-restatement`; roles subject 715, episode 120, head 48, answer 33, ritornello 23,
  countersubject 11 (`interpret_theme.py`).
- **`tNoteRole`**: one row per note (`harmony+deco`): chord, passing, appoggiatura, neighbour, escape, suspension,
  anticipation, pedal.
- **`tMovementClass`** (`authored-heuristic`), `tCell`, `tCellOccurrence`.

### 1.5 Tier 1 decoration (deterministic geometry)

Schema `src/corpus/tools/canonical/decorate_schema.py:58-110`.

- **`tNoteDeco`**: per note `mel_interval`, `leap_or_step`, `contour`, `mel_doubt`, `beat_strength`, `on_beat`,
  `degree`, `pitch_class`; `vNoteDecoStrict` withholds the melodic fields where `mel_doubt = 1`.
- **`tSlice`**: salami slices over **both staves merged** (no actuator column): `offset`, `pitchset` (pc list as
  text), `bass_pc`, `n_sounding`; built on IOI durations (`decorate_slices.slices` :26).
- **`tVertical` / `tMotion`**: intervals and motion between the two actuators.
- **`tStreamSpan`**: ambitus, tessitura, a register word per actuator.
- **`tSequenceCand`** (473 rows, 54 movements): a 3-interval unit repeated immediately at a constant non-zero
  transposition within one actuator's onset-ordered stream, chord tones included
  (`decorate_figures.sequence_candidates` :53). Melodic and sparse.
- **`tFigureShape`, `tDurHist`, `tMovementMetric`.**

## 2. Readers

### 2.1 Keyboard texture readers (Scarlatti-specific; private helpers) -- `tools/research/mine_keyboard_texture.py`

| Function | Returns / caveats |
|---|---|
| `_staff(conn, movement, upper) -> int` :57 | The actuator ID of the higher (or lower) mean-pitch staff. |
| `_staff_bars(conn, movement, den, *, upper) -> dict[int, Figure]` :65 | `{bar: ((offset_in_bar, midi), ...)}`, the **top** note per onset (bottom for the lower staff); offset `(beat-1)/den`: one metre assumed. |
| `_staff_onsets(conn, movement, den, *, upper) -> StaffOnsets` :78 | `{onset_tick: (bar, offset_in_bar, {midi: release_tick})}` with **every pitch**; drops zero-gate rows; single-metre `den`; reads the release, not `durationDoubt`. |
| `_sounding(onsets) -> Callable[[int], bool]` :92 | Whether the staff sounds at a tick (linear scan per call). |
| `_single_metre(conn, where) -> list[(movement, num, den)]` :98 | Movements whose metre never changes. |
| `_movements(conn, where)` :107 | Figure and lower-part facts per single-metre movement, grouped by metre. |
| `_grip_movements(conn)` :119 | `HandGrips` for both staves, **restricted to `_GRIP_METRES = {(3, 8)}`** (:52); loads `tScoreChord` into `Label`s (:125-128). |

### 2.2 Library readers (`src/analysis/io`, `src/corpus/tools/canonical`)

- **Grid and metre**
  - `analysis.io.canonical_grid.movement_grid(conn, movement_id) -> MovementGrid` (`src/analysis/io/canonical_grid.py:69`):
    anchored on `origin_tick`, built on the full `MetreMap` -- **handles metre changes**.
    `MovementGrid.offset(*, onset_tick) -> Fraction` (:55, whole notes); `.bar_beat(*, onset_tick) -> (bar, beat)`
    (:64). `anacrusis(conn, movement_id) -> Fraction` (:93).
  - `corpus.tools.canonical.canonical_quantise.movement_metre(conn, *, movement_id, ppq) -> MetreMap` (:73): header
    metre plus every `tMovementMetre` change; `movement_origin(conn, *, movement_id) -> int` (:93).
  - `corpus.tools.canonical.quantise_rebar`: `MetreMap` (:37; `.segments`, `.usable`), `build_metre_map` (:46),
    `segment_at(*, offset, metre) -> MetreSegment` (:73), `bar_and_beat(*, offset, metre) -> (int, Fraction)` (:89)
    -- the one authority for bar and beat; the right tool for per-bar metre in the three changing movements.
  - `quantise_grid.whole_notes(*, tick, ppq) -> Fraction` (:43).
  - `analysis.io.movement_voices`: `metre_or_refusal(conn, movement) -> (num, den) | "no_metre" | "metre_change"`
    (:35); `movement_metre` (:50, asserts one metre); `actuator_ordinals` (:59); `voice_rows(conn, movement) ->
    {actuator: [(offset, duration, midi)]}` (:65, IOI `Duration`); `mean_midi(rows)` (:77).
- **Notes**
  - `analysis.io.canonical_reader.load_movement(conn, movement_id, *, limit=None) -> Piece` (`canonical_reader.py:76`):
    rows `corpus_reader.Row(offset, midi, duration, track=actuator, bar, beat, pitch)` (`corpus_reader.py:48`;
    IOI duration); refuses unbarrable movements. `corpus_reader.open_ro(db_path)` (:65), `voices(rows)` (:108).
  - `analysis.io.canonical_stream.raw_streams(conn, movement_id, *, grid) -> {actuator: [SignedNote]}`
    (`canonical_stream.py:53`); `signed_streams(...)` (:69) collapses written-out ornaments (little effect here);
    `exact_duration` (:35).
  - `corpus.tools.canonical.decorate_read.read_movement(conn, movement, *, policy: "strict"|"flagged") ->
    list[DecoNote]` (`decorate_read.py:70`); `DecoNote` (:39): offset, duration, duration_doubt, bar, beat,
    mel_interval, contour, mel_doubt, beat_strength, on_beat, degree, pitch_class -- no ticks, no release.
  - `corpus.tools.canonical.interpret_read`: `movements(conn)` (:69), `notes(conn, movement)` (:84), `bar_range`
    (:89), `by_stream(rows)` (:102), `lowest_stream(rows)` (:119).
- **Population and provenance**
  - `analysis.io.barring.is_barrable` (:63), `partition_barrable(conn, movement_ids) -> Barring` (:94).
  - `analysis.io.selection.select_movements(conn, sl) -> dict[int, int]` (:182).
  - `analysis.io.corpus_provenance.stamp_of(conn, db_path) -> CorpusStamp` (:100), `to_json` (:128): mined YAML
    outputs carry this stamp.
  - `analysis.io.corpus_key.stated_key(conn, movement) -> StatedKey | None` (:70): the home key (catalogue first,
    then the opening `tKeyArea`).

### 2.3 Readers of Tier-2 tables

No shared library reader; each tool inlines its SQL.

- `src/analysis/form/tier2_report.py`: `report(conn, movement) -> str` (:140) renders key-area path, cadences,
  sections, themes and class; SQL constants :40-57.
- `tools/research/nvoice_chord_window.py`: `chord_windows(conn, db_path, movement_id) -> tuple[ChordWindow, ...]` (:50,
  `tHarmony` spans, staleness gate); `chord_at(windows, t)` (:80); `chord_member_pcs(root_pc, quality) -> {role: pc}`
  (:64); `chord_degree(window, pc) -> str` (:74); `is_seventh` (:55), `seventh_pc` (:59). Imports the tools-level
  `nvoice_settings`.
- `tools/research/mine_binary_plan.py:_rows` reads `tScoreMeasure` and `tScoreChord`.

## 3. DCML label handling

- **Chord-type members.** `analysis.keyboard_grips_shape._CHORD_MEMBERS` (`src/analysis/keyboard_grips_shape.py:15-24`):
  DCML chord_type -> (semitones, role); the Italian sixth read from its bass. `Label(at_tick, root_pc, bass_pc,
  chord_type)` (:29); `line_role(*, pc, label) -> "root"|"third"|"fifth"|"seventh"|"other"` (:37, asserts on unknown
  types), delegating to `common.grip_classes.chord_role(*, pc, reference_pc, members)` (`src/common/grip_classes.py:58`).
- **Label in force at a tick.** `analysis.keyboard_grips._label_at(labels, ticks, tick)` (`src/analysis/keyboard_grips.py:102`):
  the last label at or before the tick (the last `seq`); asserts one exists.
- **DCML -> corpus vocabulary.** `interpret_score_labels._QUALITY`, `_CADENCE` (:38-41); `labels(conn, movement) ->
  list[Label]` (:68) unions chords with cadence marks, ticks -> offset and bar through the `MetreMap` (its `Label` :54).
  **It ignores phrase marks.**
- **Function and inversion.** `corpus.tools.canonical.interpret_chords`: `function(root_pc, quality, tonic_pc, mode)
  -> tonic|predominant|dominant|tonicisation|other` (:81); `inversion(root_pc, bass_pc) -> 0..3` (:75);
  `chord_pcs(root_pc, quality)` (:67), wrapping `theory.chord_spelling.quality_pcs(*, root_pc, quality)`
  (`src/theory/chord_spelling.py:100`).
- **Key numerals.** `tools/corpus/dcml_key_spell.py`: `global_key(name)` (:33), `local_key(globalkey, localkey) ->
  Key` (:49), `fifths_to_pc` (:39), `pc_up` (:44) -- key numerals only (applied keys read right to left), not chord
  labels. With `dcml_movement_read.read_movement(root, name)` (`tools/corpus/dcml_movement_read.py:59`, `DcmlLabel`
  :39) they read the source TSVs, not the DB.
- **Halves from the repeat map.** `analysis.binary_journey.binary_row(*, measures, chords)` (`src/analysis/binary_journey.py:62`)
  finds the double bar from `tScoreMeasure.next` (`_double_bar_tick` :43); `relation(*, home, key)` (:37).

## 4. Chord / simultaneity detection over all notes of a staff

- **`analysis.keyboard_grips`** (`src/analysis/keyboard_grips.py`): `StaffOnsets` (:38); `lockstep(pitches, *, span)
  -> bool` (:70; >= 2 distinct pitches, one shared release, within the span); `staff_grips(*, onsets, upper, safe,
  labels, bar_length, grid, shortest, span) -> HandGrips` (:109); `GripBar` (:44), `HandGrips` (:56). Caveats: counts
  **eligible** onsets only (`common.grip_eligibility.is_eligible`, `src/common/grip_eligibility.py:15`), upper-staff
  onsets only where the lower staff sounds ("hand-safe"), **lockstep** chords only; outputs pooled, not per onset.
- **Grip classes** (`common.grip_classes`): `upper_interval(*, line, pitches)` (:40), `lower_shape(pitches)` (:47),
  `lower_class(shape)` (:53), `band(bass)` (:67).
- **Hand span.** `playability.playability_body_reach.ruled_hand_span() -> int` (:40): 12.
- **`analysis.keyboard_grips_chain`**: `rate` (:32), `chord_using` (:37), `chain` (:42), `passages` (:47), `longest`
  (:58), `restrikes` (:63), `passage_class` (:70), `row` (:76).
- **`analysis.keyboard_grips_table`**: `grip_table(movements, *, grid, shortest)` (:98), `assert_covers` (:107).
- **Other simultaneity code.** `tools/research/grip_scan.py`: `groups_of(notes)` (:63), `census(root)` (:97), `scan_piece`
  (:134) -- reads composed `.note` files, not the DB. `analysis.harmony.beat_verticals.verticals(*, upper, lower,
  grid) -> tuple[BeatVertical, ...]` (:74): two voices sampled on the beat, one pitch each. `tSlice`, `tVertical`
  (S1.5) work across both staves, not within one.

## 5. Restatement, sequence and theme classification

- **`analysis.keyboard_texture`** (`src/analysis/keyboard_texture.py`): `classify(*, prev, cur) ->
  "exact"|"transposed"|"diatonic"|"contour"|"rhythm"|"new"` (:35; both bars >= 2 onsets, equal onsets for anything
  but `new`); `RESTATED` (:26) the first four tiers (`common/constants_form.py:156`); `diatonic_shift(*, semitones)`
  (:55), `bar_cell(*, figure, bar_length)` (:60), `signature(figure)` (:71). **Top line only**, previous bar only.
- **`analysis.keyboard_texture_table`**: `movement_figures(*, bars, bar_length) -> MovementFigures` (:30; pooled, **no
  bar index** -- call `classify` yourself for per-bar tags); `lower_part_bars` (:98), `figure_table` (:64),
  `lower_part_table` (:109).
- **`analysis.piece.piece_recurrence.recalls(rows, *, bar_len, grid) -> list[Recall]`** (`src/analysis/piece/piece_recurrence.py:113`):
  every pair of bars, strongest relation per pair (literal, transposed, exchanged, loose), all notes per stream;
  `Recall(kind, bar_a, bar_b, shifts)` (:37), `bar_streams` (:44), `signature` (:53); bars under `MIN_NOTES = 4` not
  matched; input `corpus_reader.Row`s (from `canonical_reader.load_movement`).
- **Sequences.** `analysis.device.detect_seq_runs.sequence_runs(piece: DecoratedPiece, body, *, min_bars)` (:64):
  root-step runs on the legacy decorated-text `DecoratedPiece`, not the DB; `tools/research/mine_sequence_spans.py:42` wraps
  it. `tSequenceCand` (S1.5) is melodic and sparse.
- **Themes.** `tTheme` (heuristic); `corpus.tools.canonical.interpret_theme`: `head_ivs` (:46), `restatements` (:69),
  `_match` (:89).
- **Point-set pattern discovery.** `tools/research/toccata_siatec.py`: SIA -> SIATEC -> the Forth & Wiggins (2009) weighted
  cover over (onset, diatonic or semitone pitch) points of **all notes** (no voices); built for the toccata fugues on
  `canonical.db` (the same schema). Vendored: `src/vendor/barok/diatonic/analysis/siatec.py` (`SIATEC` :31),
  `sequitur.py` (`Sequitur` :30), `vocabulary.py`, `extractor.py`.

## 6. Statistics helpers and study conventions

### 6.1 Statistics helpers

- **`tools/research/texture_grammar_stats.py`** (pure): `quantiles` (:60), `share` (:79); exact tests `binomial_upper` (:90),
  `binomial_lower` (:96), `fisher_greater(hits_a, n_a, hits_b, n_b)` (:102); `overdispersion(rows)` (:114, chi2/df
  across per-piece counts); the 2-SE **backoff rule** for conditional categorical tables: `differs` (:169), `backoff`
  (:203), `backoff_table(counts, variables, ...)` (:242), `backoff_record` (:226) -- the existing tool for
  P(outcome | context), dropping unsupported conditioning variables.
- **`tools/research/mine_companion_profile.py`**: `wilson(hits, n) -> (lo, hi)` (:279); `jackknife_se(per_piece)` (:287),
  leave-one-movement-out SE of a pooled rate.
- **`tools/research/mine_quote_class.py`**: `fisher_greater` (:435), a second copy.
- **`src/analysis/series_null.py`**: `z_against(xs, *, statistic, null, rng)` (:84; permutation-null z,
  `TRIALS = 400`, `SEED = 20260801`); `has_trajectory` (:102); `full_shuffle` (:67); `diff_shuffle` (:74).
- **`src/analysis/gesture/gesture_stats.py`**: `permutation_p` (:51), `loo_accuracy` (:41), `zscore` (:19).
- **Output.** `analysis.io.mined_report.render_head(...)` (:97), `render_mapping` (:82): the mined-YAML house style.

### 6.2 Existing grip studies (`docs/Tier3_Design/scarlatti_grips/studies/`)

- **Code-impact (no corpus):** W1-01 (checker), W1-03 (writers, engraver), W1-04 (generation path), W1-05 (byte-safety
  of a `Note.chord` field), W1-06 (scorer, playability), W1-14 (M008 caps).
- **Corpus measurements:** W1-02 left-hand chord census; W1-07 right-hand chords (rate, size, metric position,
  release, harmony membership, runs, octaves, **(e) phrase position**); W1-08 hands, playability, ornaments; W1-09
  G3c vs the corpus texture (incl. `s11_chord_context`, "the other hand under a chord"); W2-01 release classes;
  W3-01 (unverified) layer models.
- **Verification passes:** W1-10 to W1-13, W2-02.
- **Design proposals:** `design_A_siblings`, `design_B_field`, `design_C_music`.
- **Chord placement (W4, after this toolkit):** W4-01 placement design, W4-02 placement findings, W4-03 style and
  line; code `src/analysis/pattern/`, tools `tools/research/scarlatti_chord_placement.py`,
  `scarlatti_chord_context.py`, `scarlatti_chord_predict.py`.

**Prior results to address.** W1-07 (e): phrase position barely moves the RH chord rate in 3/8 (bar before a cadence
16.8%, arrival 14.4%, first bar of a phrase 16.4%, elsewhere 15.4%); a restated figure keeps its chords (75.4% same
slots); persistence is the signal (P(chord bar | chord bar) 73.5% vs 11.7%). W1-02: LH chord density is flat across
the form and phrase starts; in 3/8 cadence arrivals carry a LH chord half as often as other downbeats (12.4% vs
25.4%).

**Conventions.** Read-only URI; upper staff = higher mean pitch; left join `tNoteJunk`; skip (or split) the 3
metre-change movements; a chord = an onset group of >= 2 **distinct** pitches (same-pitch duplicates collapsed); the
label in force = the last `tScoreChord` row at or before the tick, last `seq`; metric position from `tNote.beat`;
phrase zones from `tScoreMark` (arrival bar = a cadence mark's bar, approach = arrival - 1, phrase start = `{` or
`}{`, half end = a `tScoreMeasure.next` jumping back or the last bar -- this double-counts one-bar volta endings in 7
movements, W1-13). Report format: `===== summary` / `VERDICT:` / a `headline_claims` JSON list of `{claim, value,
how_measured}`, then an independent verification pass.

**Where the earlier study scripts live.** Not in the repo: another session's temp scratchpad
(`C:/Users/Momo/AppData/Local/Temp/claude/D--projects-serenda-wt-serenda-vigilant-fermat-f35fa9/f8a10977-010e-4be9-a5bd-b9e7e24c0934/scratchpad/`):
`rh_chords/` (`rhc_common.py`: `load`, `_groups`, `parse_changes`, `members`, `position`, `half_final_bars`; `s00`-
`s71`, incl. `s50_phrase.py`), `hands_play/` (`hp_lib.py`: `load`, `onsets`, `timeline`, `role_of`;
`s10_both_chord`, `s11_cadence_final`, `s20_struck_where_what`), `lh_chords/`, `layer/`, `release/`, `sc_texture/`,
`verifier/`. Present on 2026-10-10; temporary files that may disappear.

## 7. Gaps (what does not exist in the repo)

1. **No parser for `tScoreChord.label`** (numeral, inversion figures, applied `/X`, changes, key prefix). Use
   `root_pc` / `bass_pc` / `chord_type` + `key_pc`, or port `rhc_common.parse_changes`.
2. **Phrase marks are read since W4 and the phrase design** (formerly a gap): `analysis.phrase_returns.phrases_of`
   (`src/analysis/phrase_returns.py:39`) segments phrases from the `tScoreMark` phrase marks;
   `analysis.phrase_cadences.halves_of` (`src/analysis/phrase_cadences.py:45`) places the cadence marks in each half;
   `analysis.pattern.pattern_context.features` (:118) gives every onset `cad_next` (bars to the next cadence mark)
   and `phrase_in` / `phrase_out` (position in phrase).
3. **The all-metre, per-onset chord census is `analysis.pattern.pattern_points.onsets`**
   (`src/analysis/pattern/pattern_points.py:66`; formerly a gap): every staff onset with every distinct pitch,
   CHORD (>= 2 distinct pitches) and LOCKSTEP flagged, read by `tools/research/scarlatti_chord_placement.py` over
   every sonata and metre. `staff_grips` stays the eligibility-, lockstep- and hand-safety-limited 3/8 reader.
4. **No per-bar metre handling in the texture readers** (one `den` per movement): use `quantise_rebar.segment_at` /
   `MovementGrid.bar_beat` for the three changing movements.
5. **No "other hand running vs held" classifier** (only `_sounding`).
6. **No per-onset bass-motion helper** (`tNoteDeco.mel_interval` per actuator, with `mel_doubt`, or `tMotion`, joined by
   hand).
7. **No per-bar restatement output** (`movement_figures` drops the bar; `classify` is previous-bar, top-line only;
   `piece_recurrence.recalls` is the any-pair, all-notes alternative, >= 4 notes per bar).
8. **No DB-based harmonic-sequence detector** (`detect_seq_runs` reads decorated text; `tSequenceCand` is melodic).
9. **Sections are not expert** (`tSection` confidence 0.4); expert form is `tKeyArea` and the repeat map.
10. **No multivariable modelling** (no sklearn / statsmodels); backoff tables, Fisher and binomial tests, Wilson
    intervals, jackknife SE and permutation nulls exist; numpy and scipy are importable.
11. **No shared Tier-2 reader**: each tool inlines its SQL (`tier2_report`, `nvoice_chord_window` closest).
