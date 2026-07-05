# Completed

## 2026-07-02 (22:01) — Adopt master's re-mined head vocab; regenerate s1_low golden

Integration: a parallel session advanced master (f38fd88 -> 49ccaea) with a
re-mine of the mined head vocabulary (gestures/vocab/bach_gestures.yaml, "mine
head vocabulary from .note samples, no DB"). fortspinnung rides that vocab, so
the new heads change every rendered prelude and broke the s1_low port-fidelity
golden (e3c6160f -> a7ca2e70) and the ear-approved default (013fcb11 -> a2db3c09).

Operator A/B'd the new-vocab renders (newvocab_default_opening / _step /
_imitation in D:/Downloads) against the old and ruled: ADOPT the new vocab.
Merged master into s/prelude-opening (clean, no file conflicts) and regenerated
the s1_low golden (SERENDA_REGEN_GOLDENS) to the new-vocab repro output
(a7ca2e70) -- the golden's meaning shifts from "the original probe" to "the
current-vocab baseline". All fortspinnung tests green (14 passed / 1 skipped);
the opening + engine structure is unchanged, only the head notes differ.

Then ff master -> this branch, ff maurice -> master (operator earlier: "commit,
merge, ff. don't prune") -- worktree + branch LEFT IN PLACE. Full runtests.cmd /
the ~13-min corpus byte-identity guard NOT run (targeted only) -- flag it; both
fortspinnung and the gestures mining are off the compose path.

## 2026-07-02 (21:54) — Fortspinnung engine library: 7ths, halved cadences, oscillating pedal

Auditioned the 4 harmonic engines (each in its natural texture) and refined them
per operator ear-rulings. EAR VERDICTS: descending_fifths (default) + imitation_
restate ("nice") + descending_step ("very nice") landed; pedal_point needed work.

A per-engine .note-grounded faithfulness pass (samples/bach exemplars 784/775/779/
846) found the library root-skeleton faithful but harmonically DEGENERATE -- the
shared gap is that the circle vocabulary had no seventh chords. Three operator
rulings, all implemented in figuration.fortspinnung:

1. SEVENTH CHORDS. Every exemplar sounds its 7ths (779=C7/Bo7/A7/Gm7/F7; 846=G7;
   775=A7). New `seventh:` EngineStep flag -> scale.chord_pcs stacks the diatonic
   1-3-5-7. pedal_point voices its dominants as V7 (the 846 G7 the bare triad lost)
   + a richer circle (open on V, V7/I6-4 alternation, IV6-4 plagal touch, cadential
   V7->I; a literal V-over-tonic-pedal is inexpressible -- pins must be chord tones).

2. CADENCES TOO FREQUENT -> HALVE. Each prelude was one 8-chord circle then a close,
   so the arrival landed every ~2.5 bars. render_period(repeats=N) spins the circle
   N times before the single close; production ships repeats=2.

3. A HARPSICHORD DRONE MUST NOT SOUND ONE PITCH FOR A WHOLE BAR. A held pedal cannot
   sustain; it must move BEFORE its own continuous time reaches a bar and return
   ("the drone is 2 pitches"). period._pedal_octave flips the held bass 0<->+12 on
   the chord that would otherwise carry the current octave to a full bar (verified:
   longest same-pitch span 0.9375 bar, none >= 1). A moving bass never triggers it.
   The broken/sparse moving-bass pedal was auditioned and REJECTED (loses the pedal).

STRUCTURE (M008 hook): render_period grew to 39 statements -> extracted the per-chord
render into _render_chord over a mutable _PeriodThreads accumulator (L022-exempt: a
per-period scratch), leaving render_period at ~13. chord_pcs added to scale.py; triad
stays the 3-note wrapper.

BOB (ear, operator): fifths/imitation/step land; the pedal now moves (2-pitch octave
oscillation) instead of droning, over a V7/I6-4 dominant prolongation; cadences fall
half as often.
CHAZ (architecture): engines stay A003 DATA; the seventh flag + repeats + pedal
oscillation are all opt-in and default-off at the library level, so the three approved
engines and the s1_low repro golden are byte-identical (e3c6160f). pedal_point's circle
is the only changed engine datum.

VERIFY: lawcheck clean; validate.py 114 OK; fortspinnung reproduction+engine-library+
opening tests 14 passed / 1 skipped (incl. new seventh + pedal-duration guards); repro
golden e3c6160f unchanged. Full runtests.cmd NOT run (targeted only) -- flag it. The
fortspinnung package is off the compose path, so the ~13-min corpus byte-identity guard
is unaffected.

STATE: committing on s/prelude-opening, then ff to master + ff maurice (operator:
"commit, merge, ff. don't prune") -- the worktree + branch are LEFT IN PLACE.
DEFERRED: the modulating descending-fifths (784 secondary dominants) = a chromatic-root
vocabulary build; the Step-5 cadence library.

## 2026-07-02 (20:36) — Fortspinnung: invention solo-and-answer opening as production default

The generator opened every prelude with the bass on the first attack
(solo_chords=0). Operator directive: Bach preludes usually start with a soprano
solo, the bass entering after a starting flourish.

GROUNDING (samples/bach .note fan-out, 27 pieces = all 14 two-part inventions +
13 little preludes/praeambula; 26 parsed). The solo-opening distribution is
BIMODAL: 7/26 no solo (both voices on the downbeat), 11/26 a one-16th sliver
(bass on downbeat, figure joins -- our current 784-style texture), 8/26 a
genuine 0.5-2 bar soprano solo. DECISIVE: every one of the 7 substantial (>=1/2
bar) solos is answered IMITATIVELY (BWV775 subject two octaves down; BWV779 an
octave down); 0% of the short/zero openers are. A real soprano-solo opening is
inseparable from an imitative answer -- it rides the carrier-swap dialogue, not
a held/broken bass.

OPERATOR EAR-CHOICE (A/B on three renders in D:/Downloads): B = the invention
solo-and-answer, ~1 bar solo (solo_chords=3). Rejected the in-idiom minimal
alternative (a 1-chord non-imitative sliver matching the 846a/924/999 arpeggio-
prelude family).

CHANGE (all in figuration.fortspinnung). Hoisted the production recipe to named
constants in audition.py: PRODUCTION_SOLO_CHORDS=3, PRODUCTION_CHORDS_PER_LEAD=4,
PRODUCTION_FOLLOWER=held, PRODUCTION_BASS=broken; single-source _production_recipe
+ production_batch_events/bytes. prelude_audition.py CLI now defaults to these;
--chords-per-lead 0 still reaches the static broken texture. The library defaults
on batch_* stay held/static, so the repro golden is untouched. New falsifiable
guard tests/fortspinnung_opening_test.py (own file to respect the M008 module
cap): the low voice must enter strictly after the soprano; the no-solo render is
the rejected fixture. Doc: bach_prelude_grammar.md gains an "opening" ruling.

BOB (perceptual, operator's ear): open_B chosen -- the soprano states the running
head alone for ~a bar, the low voice enters answering it, then the running line
trades between the hands (the 775/779 opening), over the ear-approved descending-
fifths engine.

CHAZ (architectural): the opening is the pre-existing carrier-swap dialogue
(dialogue.py) + rung-4 voice-led answer (answer.py) + the solo_chords tacet knob
(period.py), promoted to the production default via audition.py recipe constants.
The repro path forces solo_chords=0 / static, so s1_low.mid is byte-identical.

VERIFY: repro sha e3c6160f (== golden, unchanged); flagless production default
sha 013fcb11 (== the operator-approved open_B); lawcheck clean; validate.py 114
findings OK; pytest reproduction+opening 8 passed / 1 skipped (golden-regen).

STATE: committed on s/prelude-opening, NOT merged (awaiting the operator's full-
arc audition per the task). Full test suite (runtests.cmd) NOT run -- targeted
only; flag it. Engine-variety audition (descending_step/pedal_point/
imitation_restate, merged @8c333a7 but unauditioned) remains the open Step-4
item.

## 2026-07-02 (18:35) — samples/ analysis README (.note parse guide)

Added `samples/README.md` -- a self-directed guide to parsing `.note` files for
musical analysis: the `## key value` header (sourceFile/notes/polyphony/inferpitch/
infermode/timenum/timeden/tempo/tracks/numinstruments/instruments), the CSV columns
(offset/duration in WHOLE NOTES, track=voice, bar/beat, pitch-name), how to read
grammar off it (split by track, same-offset=simultaneity, recurring pitch=pedal/axis,
sequence=Fortspinnung, trust notes over inferred label), and gotchas (times are whole
notes not ticks; only first <=128 notes; the .mid is a lossy 120-BPM re-render -- read
the .note, listen to the .mid). Written after the acid test where .note analysis beat
.mid decisively. gitignore switched to `/samples/* + !/samples/README.md` so only the
guide is tracked, not the 7502 generated files.

## 2026-07-02 (18:21) — Samples: add tracks header + re-extract baroque at 128 (limit 128)

**What.** Follow-ups on the samples: add the `tracks` metadata line, and make
every composer's opening reach the sample limit (the baroque set was only 64
notes deep).

- **`## tracks` added** to the .note header (vPiece.Tracks, the post-normalise
  non-empty voice count) -- it was missing. Order: ...tempo, tracks,
  numinstruments, instruments.
- **build_baroque re-extract depth is now a CLI arg** (`--notes`, default 64;
  also `--corpus`), and converted its print to logging. Re-extracted the 7
  contemporaries (handel/vivaldi/telemann/purcell/pachelbel/corelli/rameau) from
  all.db at **128** notes/piece, then re-ran the prep chain
  (setmetadata+normalise -> ensure_vpiece). The head miner is unaffected -- it
  reads only the first ~64 notes.
- **setmetadata gained `--corpus`** so the whole chain can target the main corpus
  (it was hardcoded to the worktree corpus).
- **build_samples `--limit` default 100 -> 128** (match the extract depth), and it
  now **overwrites in place** instead of rmtree (a folder open in a viewer gave
  WinError 32 "device busy"; filenames are piece-stable so overwrite is
  equivalent and Windows-robust).

**Ran** build_baroque --notes 128 -> setmetadata (7 DBs) -> ensure_vpiece ->
build_samples --limit 128. Regenerated all 3751 samples.

**Verification.**
- Every .note now carries `## tracks`; header e.g. telemann `## notes 128 /
  tracks 2`.
- .note note-rows min/median/max: bach 44/128/128, scarlatti 128/128/128,
  handel 21/128/128, telemann 128/128/128, vivaldi 128/128/128 -- the baroque
  set reaches 128 (short pieces write all their notes); previously 64.
- Tests: build_samples_test now asserts the tracks line; 10 targeted tests pass;
  lawcheck clean on the four changed files.

**Bob (perceptual).** The baroque .mid openings now run twice as far (128 vs 64
notes) before stopping, so an audition hears more of the opening paragraph; still
a flat 120 BPM, still not a composition change.

**Chaz (architectural).** The corpus-prep chain is now uniformly parameterised
(build_baroque --notes/--corpus, setmetadata --corpus, ensure_vpiece --corpus,
build_samples --corpus/--samples/--limit), so re-extraction at any depth is one
pass. Caveat unchanged: for the openings extracts `## notes` is the extract depth
(<=128), not the true full-piece count (that lives only in all.db); bach/scarlatti
`## notes` is the real total. build_subset still emits empty tracks (normalise
drops them downstream). samples/ + corpus DBs stay gitignored; the commit tracks
the four source files + this log.

## 2026-07-02 (18:06) — Per-piece .note/.mid samples + vPiece corpus repair (gestures)

**What.** Readable per-piece samples for analysis (.note is easy to read, MIDI is
not), plus the corpus-view repair they need.

- `tools/ensure_vpiece.py` (new, governed). vPiece / vNote join tScale, tInstrument
  and tComposer, which build_subset never copies -- so a fresh extract lacks them
  and the view. This copies from a reference DB whatever a target is missing (the
  three reference tables), then DROP+CREATEs vNote and vPiece from the reference
  so every vPiece is the canonical one that keys off **inferpitch/infermode**. A
  guard refuses a reference whose vPiece does not (falsifiable).
- `tools/build_samples.py` (new, governed). Per piece: first 100 notes as a .note
  CSV, preceded by `## <key> <value>` comment lines from vPiece (sourceFile, notes,
  polyphony, inferpitch, infermode, timenum, timeden, tempo, numinstruments,
  instruments), then the matching .mid rendered by tools.note_to_midi
  (.midi -> .mid). Output: `samples/<composer>/<id>_<name>.{note,mid}`.

**Corpus state found + fixed.** Only telemann/scarlatti/handel had the current
vPiece; vivaldi/corelli/pachelbel/purcell/rameau lacked the reference tables and
views entirely, handel lacked tComposer (breaking its vPiece), and **corpus/bach.db
had lost its vNote/vPiece** (a stale 350KB WAL -- an earlier interrupted view-drop
that got checkpointed on a connection close). So the corpus bach.db was not a safe
reference; used the healthy source master `barok/db/bach.db` (vPiece 3031 chars,
inferpitch+infermode; all three reference tables). ensure_vpiece then fixed all 9
corpus DBs (handel +tComposer; vivaldi/pachelbel/purcell/rameau +3 tables; bach's
views restored). Checkpointed every WAL to a clean single-file state afterward, so
the vanish cannot recur.

**Ran** (barok venv, main corpus): `ensure_vpiece --reference barok/db/bach.db`
then `build_samples --samples serenda/samples`. 3751 pieces in ~30s ->
bach 1883, telemann 102, handel 508, scarlatti 1048, vivaldi 210.

**Verification.**
- All 9 vPiece queryable; 0 pieces with 'missing' inferpitch/infermode.
- Per composer, `.note count == .mid count == DB piece count`.
- Sampled 8 pieces/composer: header inferpitch/notes/instruments match vPiece;
  full pieces (bach/scarlatti) capped at exactly 100 rows with the true total in
  `## notes`; extracts (<=64 notes) uncapped; each `.mid` note_on count == its
  `.note` row count (conversion faithful, voices preserved).
- Falsifiable tests: build_samples_test (format), ensure_vpiece_test (copy +
  idempotent + guard) -- 7 pass. lawcheck clean on all four files.

**Bob (perceptual).** The .mid renders each opening at a flat 120 BPM (note_to_midi
fixed tempo) with the original voices split across MIDI tracks -- enough to hear
the gesture; the real tempo lives in the `## tempo` header for the eye. Nothing
here is a composition change.

**Chaz (architectural).** Two governed tools sit beside the vendored note_to_midi
they reuse. ensure_vpiece is reference-driven (no embedded view SQL -- DRY) and
idempotent; build_samples reads vPiece for metadata (single source of truth) and
the raw tNote window for notes, using a read-only connection so the big DBs are
never locked. samples/ is gitignored generated output (repo-root .gitignore), so
the commit tracks only the tools, tests, and ignore rule -- not the 7502 files or
the corpus DBs. Follow-up: build_subset should copy the reference tables + views
(or run ensure_vpiece) at extract time so the gap never reopens; and bach still
carries ~94 tempo-'missing' pieces (only telemann/vivaldi were normalised), which
surface as `## tempo missing` -- run corpus_normalise on the rest if desired.

## 2026-07-02 (17:33) — telemann/vivaldi corpus normalise -- tempo default 99 + drop empty tracks

**What.** Two corpus data-quality anomalies the operator flagged in telemann
(and vivaldi, same defect), fixed in place.

- **Missing tempo -> default 99.** telemann had 2 tempo-less pieces (12108,
  12141), vivaldi 21. `build_subset` copies source tMeta verbatim, so pieces the
  source never tempo-tagged stay tempo-less.
- **Empty tracks overcount voices.** telemann carried 50 note-less tracks across
  19 pieces (e.g. piece 12147: 10 tracks, 2 with notes), vivaldi 163 across 76.
  `build_subset` copies every tTrack row, including tracks whose notes fell
  outside the 64-note opening window (or were empty at source).

**Where.** New governed module `tools/corpus_normalise.py`
(`default_missing_tempo` inserts tempo=99 where absent; `drop_empty_tracks`
deletes tracks with no notes; both idempotent). The vendored, lawcheck-exempt
`setmetadata.py` calls `normalise_corpus(db)` right after opening the DB, so new
serenda logic stays lawchecked while the prep stays a single command. Chose
in-place normalise (operator ruling) over re-extraction: existing notes/metadata
untouched. Did NOT duplicate the fix in `build_subset` -- every extract goes
through extract->setmetadata, so the normalise pass cleans future extracts too.

**Ran** `python tools/setmetadata.py telemann vivaldi`. Normalise reported:
telemann defaulted 2 tempo + dropped 50 tracks; vivaldi 21 + 163. Copied both
fixed DBs back to the live `serenda/gestures/corpus/`.

**Verification.**
- telemann: no-tempo 0, empty tracks 0 (354->304 tracks), pieces 12108/12141 now
  tempo=99. vivaldi: no-tempo 0, empty tracks 0 (1147->984).
- Mining byte-stable after the structural change: telemann 213 sigs / 306
  windows, vivaldi 469 / 620; piece_key still 102/102 and 210/210.
- New falsifiable test `gestures/tests/corpus_normalise_test.py` (3 checks: fixes
  exactly the gap + empty track; drops only note-less; idempotent) -- passes;
  lawcheck clean on the governed files.

**Bob (perceptual).** Nothing the operator hears changes: the pipeline renders at
a fixed BPM (tempo meta is not read) and the dropped tracks held no notes. This
is data hygiene -- a voice count or tempo read taken off the corpus is now honest
rather than inflated/absent.

**Chaz (architectural).** The two fixes live in one governed, idempotent module,
called from the vendored setmetadata rather than inlined (so the exemption does
not swallow new serenda code) -- and because it runs in the standard
extract->setmetadata prep, it is the single home for both normalisations; no
`build_subset` duplication. The extractor's own faithfulness gap (emitting
note-less tracks) is left for a future pass since the normalise makes the end
state correct regardless. `runtests.cmd` not run (standing convention); the
corpus DBs stay gitignored, so the commit tracks only the module, the test, and
the setmetadata wiring.

## 2026-07-02 (16:57) — Corpus tools staged + telemann/vivaldi metadata set (gestures)

**What.** Staged three corpus-prep scripts into `gestures/tools/` and filled the
missing inferred-key / transposition / polyphony metadata on the two corpus DBs
that lacked it (telemann.db, vivaldi.db).

- `tools/setmetadata.py` â€” vendored from BarokV4 `source/main/setmetadata.py`.
  The `Set_Meta_Data` analysis is copied verbatim; only the two seams that reach
  outside gestures/ are adapted (documented in the module docstring, same reason
  corpus_io.py gives): DB open goes through `pipeline.corpus_io.open_corpus`
  (â†’ `gestures/corpus/<name>.db`) rather than `open_database`/`get_project_path`
  (which resolves into `barok/db`, outside serenda â€” and telemann/vivaldi aren't
  there); logging uses stdlib `logging` (BarokV4's `get_logger` pulls `colorlog`);
  the `Progress` ETA is dropped (pulls `scipy`). Both `colorlog` and `scipy` are
  absent from the venv and unused by the pipeline; adding them would break the
  charter's "copy deps in, never add an external one" rule.
- `tools/note_to_midi.py` â€” vendored verbatim (only needs `mido`, already in the venv).
- `tools/midi_to_note.py` â€” vendored; its two `shared.constants` values
  (NOTE_NAMES, VALID_DURATIONS_SORTED) inlined so it is self-contained.

**Why.** telemann (102 pieces) and vivaldi (210) were the only 2 of 9 corpus DBs
missing the setmetadata layer. They were lifted from all.db by
`tools/build_baroque.py`, which copies only the source tMeta; setmetadata was
never re-run on them (the other seven carry it). Missing types: inferpitch,
infermode, transpose, transposepitch, transposemode, polyphony, polybar (+ badkey).

**Ran** (barok venv, `PYTHONPATH=.`): `python tools/setmetadata.py telemann vivaldi`
â€” all 312 pieces processed â€” then copied the fixed DBs back into the live
`serenda/gestures/corpus/`.

**Verification.**
- tMeta now complete: telemann 102/102 and vivaldi 210/210 for all seven
  previously-missing types; keypitch/keymode also filled telemann's 19 source
  gaps by inference; badkey on 48 telemann pieces (in line with bach's ~54%
  inferred/source mismatch on 64-note openings).
- `corpus_io.piece_key`: telemann 0â†’102, vivaldi 0â†’210 pieces now resolve a Key.
- Real miner (`pipeline.collect.mine_composer`) on telemann: 213 signatures over
  306 windows, figures carrying correct habitat (G major).

**Bob (perceptual).** No audio here â€” this is corpus provenance, not composition.
For the ear-loop it means telemann/vivaldi mined heads now carry a trustworthy
key habitat (mode/tonic) from the same cadence-weighted inference as the other
seven composers, not a runtime Krumhanslâ€“Schmuckler guess. When the operator
auditions the Baroque-baseline vocabulary, the "G major / D major" labels on
Telemann and Vivaldi heads are now as reliable as Bach's. No note the operator
would hear changes; the labels behind them are now honest.

**Chaz (architectural).** This closes a uniformity hole, not a crash. The
head-miner keys via `fastload._key_for`, which has a K-S fallback for un-keyed
pieces, so mining never failed on these two â€” it silently ran on the documented
"recovery" path while the rest ran on stored inference. The no-fallback consumer
(`corpus_io.piece_key` via `infer_signature`) returned None for them, and
`transpose*`/`polyphony*` (no fallback anywhere) were absent. After the fix all
nine DBs present an identical metadata layer, so provenance is uniform by
construction (the same principle collect.py enforces for extraction). The tool
is the canonical second step of the corpus-prep sequence (build_baroque â†’
setmetadata) and is a no-op on the seven already-populated DBs (idempotent
`_add_replace_meta`). Follow-up: build_baroque does not auto-run setmetadata, so
a future extract can reintroduce the gap â€” wiring them together (or a validator
asserting every corpus DB carries inferpitch) would make the invariant
mechanical. Left un-wired this pass (build_baroque needs external all.db and is
a rare manual step).

**Tests.** Existing `gestures/tests/` are pure-unit (no DB fixtures, per the
functional-core convention); setmetadata is an imperative DB shell, validated
here on live data (312 pieces, end-to-end miner) rather than a fabricated
fixture. `runtests.cmd` not run (standing convention) â€” flagged for the operator.
Scope note: the two DBs are gitignored, so the commit tracks the three tool files
plus the lawcheck change below (never the corpus data).

**Lawcheck.** The three tools are copied verbatim from BarokV4/andante and trip
serenda laws those trees predate (L001 try/except, L016 print, L022 frozen
dataclass). Per operator ruling (2026-07-02, "this is pre-existing code, modify
the lawcheck to allow"), added a per-file `# lawcheck: vendored` opt-out to
`lawcheck_run.py` (skips every checker, per-file and the M006 cross-file scan) and
marked the three scripts with it. Reserved for verbatim vendor code; serenda-
authored code stays governed (the marker only counts as a leading comment, so a
mention in a string never self-exempts). Shipped a falsifiable test pair in
`lawcheck_test.py` -- the marker exempts a triple-violation fixture, and an
absent/in-string marker still flags. 21/21 lawcheck tests pass.

## 2026-07-02 (16:01) — Fortspinnung engine library (S2 Step 4) + rosalia exactness fix

Committed the engine-library work (was uncommitted in the worktree) as 2f4ce29
on s/figuration, then integrated.

WHAT LANDED
- EngineStep gains a pinned-bass scale degree + `follow`; three bach.db-grounded
  engines: descending_step (BWV 779 rosalia), pedal_point (846), imitation_restate
  (775); a `solo_chords` Bach-solo opening. All default-off (default engine
  descending_fifths, solo_chords=0, held bass = byte-identical to the S1 golden).

FIX (found by running the new tests, which had never run -- the commit that would
have run them was blocked by the M008 pre-commit hook)
- descending_step's soprano `follow` seat used a fixed "prev - 2 semitones" guess,
  snapped to the nearest chord tone, which could drift to a third. Replaced with
  the EXACT diatonic step below (new scale.step_below, computed in period.py which
  knows the key): one true degree down every chord, in major and across the
  harmonic-minor augmented second alike. The test now asserts seat == step_below
  (in F major and G minor) rather than a "1-2 semitone" bound that wrongly excluded
  the augmented second.

STRUCTURE (M008)
- Triad math moved engine.py -> scale.py; render_period close -> _close();
  engine-library tests split into fortspinnung_engine_library_test.py. Every
  touched module/function back under the size caps.

VERIFICATION
- lawcheck (cheap tier) green on all touched files; targeted pytest green
  (fortspinnung_reproduction_test + fortspinnung_engine_library_test: 12 passed,
  1 skipped -- the regen-golden guard). The S1 byte-identity reproduction guard is
  green, so the default path is unchanged.

NOT DONE / FLAGS
- The full corpus byte-identity guard (~13 min) and runtests.cmd were NOT run here
  -- run before relying on the wider suite. fortspinnung is still the interim
  audition shell (not wired into compose()), so the corpus is not exercised.
- EAR-GATE OPEN: the three new engines have NOT been auditioned. They are default-
  off; audition (render to D:/Downloads) before enabling any as a default.

## 2026-07-02 (12:47) — S2 Step 3 rung 4: voice-led imitative answer (canon)

Built rung 4 -- the follower is now a VOICE-LED imitative answer (new module
src/figuration/fortspinnung/answer.py), replacing the fixed held/sparse follower.
Per chord it picks the low-ladder chord tone minimising a soft cost against the
lead: a parallel-perfect VETO (reusing the canonical D013 predicate
checker.piece_checker.is_parallel_perfect_pair, L017) + an echo pull toward the
lead's direction (-> idiomatic parallel 3rds/6ths) + smoothness. The (follower,
lead) pitch threads across each lead-stretch, reset at the swap.

Design decision (Plan agent + verified): purpose-built chooser in our MIDI/ladder
space, NOT the episode soft-cost solver -- the solver is degree-indexed natural-
minor and would FLATTEN the V chord's harmonic-minor raised leading tone (the
representation bridge bites), its unit is a whole metric grid not a 2-note
per-chord echo, and it needs a metre we don't have. A007 satisfied by reusing the
IDEAS (parallel veto, contour pull) + the canonical predicate, realised in this
model's representation (the CpsatSolver-refuses precedent).

Non-negotiable #2 honored: solved, not a shifted copy (a copy = dead parallel
octaves). True D013 parallel-perfects vs the lead: 0-2 (held cpl=2 = 0), vs a
copy which would spike to dozens -- guarded by check_answer_avoids_parallel_perfects
(<=3). Deterministic (argmin, ties to lower rung; A005). Static path byte-
identical (held e3c6160f, broken af070270). render_period statics extracted to
_static_chord for M008. Auditions D:\Downloads\s4_canon_cpl4_{held,sparse}.mid.

## 2026-07-02 (12:10) — S2 Step 3: carrier-swap dialogue (first cut, rung 3)

Built Step 3 first cut -- the carrier-swap dialogue (src/figuration/fortspinnung/
dialogue.py). The running mined-head figure now MIGRATES between the two
registers every swap_period chords; the idle register plays the FOLLOWER at
held (clearest) or sparse -- never broken (the operator readability rule; the
renderer asserts it). Voice 0 = high register, voice 1 = low; the 16ths split
exactly evenly between them (v0=140/v1=140), so the lead genuinely trades.

A held/sparse follower against a running lead moves obliquely -> counterpoint-
safe by construction (measured 7-9 parallel-perfect/336, wide-register). This is
rung 3 (role-trading with a FIXED light follower); rung 4 (a voice-led imitative
ANSWER solved via the soft-cost solver -> canon, BWV 775) is next.

Static path (swap_period=None) untouched: held byte-identical e3c6160f, broken
af070270. Guards added: figure runs in BOTH voices + differs from static; a
broken follower is refused. Auditions: D:\Downloads\s3_swap1_held.mid,
s3_swap2_held.mid, s3_swap1_sparse.mid. Awaiting operator ear.

## 2026-07-02 (11:47) — S2: bass intensity knob (held < sparse < broken < running)

Operator (2026-07-02): "s2_prelude_broken great but really intense; we need a
less intense bass so that when they switch voices it's obvious who the intense
lead is -- an intensity knob."

Made the bass density a first-class INTENSITY knob (src/figuration/fortspinnung/
bass.py) -- an ordered scale of notes-per-chord: held(1 root, full span) <
sparse(2) < broken(3) < running(fills the 16th grid). Distribution tiles the
16th grid, extra 16ths on the earliest notes. broken preserved BYTE-IDENTICAL
(sha af070270); held preserved byte-identical (sha e3c6160f). Renamed the param
bass_mode -> bass_intensity through render_period / audition / CLI (--bass).

This is the primitive the Step-3 carrier-swap dialogue rides: lead runs,
follower dials down, the swap trades intensities so the ear tracks the lead.

Auditions D:\Downloads\s2_bass_{held,sparse,broken}.mid. Counterpoint (parallel
perfect 5th/8ve motions vs soprano): broken 0/336, sparse 12/336 -- the sparse
parallels are WIDE (bass ~2 octaves below, parallel-twelfths Bach writes freely)
and are a fixed-arpeggiation artifact the Step-3 voice-led solver removes. Guard:
a wiring test asserting the 4 intensities differ and are strictly ordered in
bass-note count.

## 2026-07-02 (11:24) — S2 Step 1-2: bass as a first-class figure (arpeggiated bass, first cut)

Built the reframed sequence Steps 0-1 (enabling refactor, byte-identical) + a
first Step 2 arpeggiated bass. The bass is now a first-class figure() call
(src/figuration/fortspinnung/bass.py) instead of a bare held root:
  held     -- the S1 sustained root (default; repro byte-identical, sha e3c6160f)
  broken   -- coarse descending broken-chord in 8ths (light 784/785 complement)
  lockstep -- 16th broken-chord on the soprano grid (847 texture)
Extracted PeriodEvent to events.py (breaks the period<->bass cycle). bass_mode
threads through render_period + the audition shell, default held.

Counterpoint measured (soprano vs bass parallel perfect 5ths/8ves on the 16th
grid, production odd-heads): held 3/336, broken 0/336, lockstep 3/336 -- the
descending arpeggiation is clean by construction (contrary to the ascending
head). Auditions: D:\Downloads\s2_bass_broken.mid, s2_bass_lockstep.mid.

This is the FIRST-CUT bass: a fixed arpeggiation, NOT the voice-led migrating-
role dialogue (that is Step 3, via the I1 soft-cost solver). Guards: byte-
identity of held (golden) + a wiring guard that broken/lockstep diverge.
Awaiting operator ear before Step 3.

## 2026-07-02 (09:26) — Bach prelude GRAMMAR analysis (9 pieces) -- reframes the roadmap

Analysed 9 real Bach pieces from bach.db (846/847/999/926/942 preludes +
784/785/775/779 inventions) to extract the GENERATIVE GRAMMAR of the prelude
language, not the vocabulary. Deliverable: docs/Tier3_Design/bach_prelude_grammar.md.

Headline (verified against note data): the running-16th line is a ROLE that
MIGRATES between two invertible voices on a swap schedule -- NOT a soprano
figure over a held bass. 8/9 pieces are complementary/imitative dialogue; only
846 is homophonic (and even its bass is a structural pedal dyad, not a bare
root). Our generator sits at the ONE texture Bach uses least.

Six grammar axes (engine / harmonic-rhythm / figuration-fixity+family / texture-
rung 0-4 / subject / density) + an R1-R6 generative rule cascade + the metric-
slot figuration law + a four-way complementary-second-voice rule.

Two non-negotiables (critic-verified): (1) the running line is a migrating role,
not a promoted bass -- build a carrier-swap scheduler, don't just fill the bass;
(2) imitation is NOT literal transposition (784's "-12 canon" holds only for the
head: 46/215 notes) -- solve the answer voice-led (the I1 soft-cost solver),
don't copy it.

Reframed build sequence: Step0 voicing spine -> Step1 figuration grammar
(byte-identical default) -> Step2 arpeggiated bass (784/785 ask) -> Step3
carrier-swap + voice-led imitation -> Step4 engine library (775/779 variety) ->
Step5 cadence+density. This REPLACES the old S2 order (cadence was step 2; it is
now step 5). Awaiting operator steer before building.

