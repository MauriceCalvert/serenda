# Completed

## 2026-07-11 (14:33) — banalyse rameau_clavecin (solo harpsichord, grammar depth)

Ran banalyser on Rameau's solo harpsichord corpus. Authored work-set
rameau_clavecin (analysis/data/worksets/): the 21 rameau.db pieces with
NumInstruments==1 (Pieces de clavecin + Nouvelles suites), excluding the
operas/ballets and the orchestrated Les Sauvages (9477). Ran opening.js +
form.js at grammar depth (32/32 opening agents clean; form 30/31, one verify
agent hit the retry cap -> 3 of 4 PARTIAL verdicts).

Persisted docs/Tier3_Design/rameau_clavecin_analysis/ (README + opening/form
dossiers + result.json each validating against analysis/schema.py + features).

Findings, honesty order:
- VOCAB: DIALECT fingerprint = agrement saturation, echange-de-mains carrier-swap,
  trois-mains+bariolage, musette/tambourin drone. NEVER-REPRODUCE = named head-motif,
  verbatim rondeau refrain, chromatic-lament complex (esp. L'Enharmonique 9478 pivot).
- FORM: 7 families; sections marked by key/register/hand-balance/homorhythm, never
  metre/tempo. ~b1 markers fire on notated repeats, not returns. Law D017 continuous_flow
  NOT uniformly obeyed (rondeau + sectional-toccata cadence internally).
- GRAMMAR (reuse map): 3 maximally-distinct opening picks route onto existing audited
  models -- figuration/fortspinnung (Am), periodic/chordal (G menuet), imitative/dialogue
  (Em rigaudon); picks 1&3 pure data, pick 2 the only render-code touch (default-OFF).

Faithfulness verified; musical value is the operator's ear. All headline claims PARTIAL
(families hold; per-piece key/metre/tempo corrected). Grammar-scaffold assembly is full-depth,
not run.

## 2026-07-11 (14:28) — Gesture-stream ruler (finding #118 D1) + falsifiable validator

ï»¿Built the gesture-stream acceptance RULER (finding #118 Deliverable 1) -- the
composer-CHARACTER instrument -- as a maintained repo tool + falsifiable validator.
On s/gesture-stream (design milestone already on master @e3dc445).

WHAT: analysis/gesture_{verbs,features,regions,stats,ruler}.py + tests/gesture_ruler_test.py.
- gesture_verbs: the FROZEN 6-tonal + 6-rhythm alphabet + declarative first-match
  classifiers (A001), lifted from the validated validate_method2.py so the proof holds.
- gesture_features: the 29-d vector (melody/bass reduction + coordination); tonic-invariant.
- gesture_regions: bulk-load a region from the sanctioned gestures/corpus/*.db (InferPitch
  tonic, not keypitch). ONE query, not per-piece corpus_reader.load_piece (7s/piece ->
  ~1h/region on these unindexed DBs -- caught + fixed during verification).
- gesture_stats: z-score/centroid/LOO/permutation-p + the NEW set-vs-region membership
  scorer (the acceptance semantics the prototype lacked).
- gesture_ruler: API + CLI + the battery.

VALIDATOR (cannot-fail-proves-nothing): 10 tests pass. UNIT tier (no corpus, always runs):
classifiers read contour/duration, identical distributions do NOT separate, disjoint ones
DO, membership ranks correctly, shuffle preserves the grid. CORPUS tier (skip when the
gitignored DBs are absent; runs in the main checkout): must-flag Bach vs Telemann (p<0.05,
LOO>0.6), must-not-flag Bach vs Bach (null LOO<0.6), order-scramble collapses the separation.

RULINGS honoured (2026-07-11): the ruler is a CHARACTER/provenance floor, EXEMPT from "ear
is the only oracle" (measures provenance, not quality), never a taste score; regions =
sanctioned corpus DBs, not all.db. Finding #118 D1 -> IMPLEMENTED (D2/D3 open); rules
D009->V001; the cited gesture_stream_method.md revived (doc-drift closed).

VERIFY: lawcheck clean (M008/A001/A009/no-print) on all 5 modules + the test; 10/10 pytest;
validate.py OK (146 findings).

BOB (perceptual): nothing to hear -- a measuring instrument, not a generator.
CHAZ (architectural): the throwaway research ruler (raw SQL on all.db, module-global RNG,
keypitch) is now a maintained tool routed through the sanctioned corpus reader, seeded
explicitly, split into small single-purpose modules, with a falsifiable validator that runs
in the harness -- the reverse of the prototype's sins.

## Bob (perceptual)

The fore-statement no longer clangs. The bass had been marching in bare octaves
with the tune -- G/42's V bass traced D-A-F# under a melody falling D-A-F# an
octave up; it now traces D-F#-D, an independent line. Where voice 3 used to double
the melody's octave it now fills the full triad. A/43's closing tonic of the
statement enters on the fifth and settles onto the root by the end of its
arpeggio -- a softer landing than a root thump, but the foundation still arrives.
Cleaner two-part-plus-fill counterpoint; the descending-broken character is intact.
The C audition key is byte-identical (untouched).

## Chaz (architectural)

Prevention at source (D013), not a repair pass -- no new module, no post-hoc fixer,
A005/D008 intact. Both fixes reuse the single parallel-perfect authority (L017):
the bass the pairwise predicate (exact for the running-16th lead), the fill the
across-rest `find_pair_parallels` (the checker's own common-offset walk). The
planner imports the checker's pure predicate, consistent with bass_engines/answer.
One residual debt: the seat cannot preserve root-in-bass at an unresolvable V->I
octave and falls to an inversion; a forward-departure fix (two-pass soprano-then-
bass generation) would keep root position but is a larger change, deferred.

## Verification (the checker is the oracle)

16-combo x 2-seed sweep: Vordersatz (bars 1-2) parallel-clean in ALL 16; total
whole-piece parallel errors dropped or held in every combo, none rose. Classifying
every residual `(0,1)` parallel by bass texture found ZERO from the
broken/sparse/running static bass -- all are dialogue-follower / `ornament` #0121 /
ending-close (separate paths, cf. #131), out of #0141's scope. Falsifiable guards
added: `tests/fortspinnung_broken_bass_voice_leading_test.py` (unit; ships the
paralleling fixture + a byte-identity control) and
`fortspinnung_vordersatz_test.py` (fill across-rest veto unit + the acceptance
sweep). Touched-area tests: 73 pass. Auditions (harpsichord4, VCSL Flemish/415)
rendered to D:/Downloads: C after (=before), G before/after, A/43 before/after --
awaiting the operator's ear before commit.

Files: src/figuration/fortspinnung/{bass.py, bass_engines.py, fill.py};
tests/fortspinnung_broken_bass_voice_leading_test.py;
tests/fortspinnung_vordersatz_test.py; workflow/findings/0141-*.md (-> implemented).

## 2026-07-11 (13:17) — Phase E1: re-home ritornello onto the shared grammar engine

Executed Phase E1 of the analysis harness (analysis_harness.md S13): decomposed
`src/ritornello/` (23 modules) into a shared, genre-agnostic engine
`src/grammar/` + a genre package `src/grammar/verbs/ritornello/`, with the
four-layer data stack at `data/grammars/ritornello/`. Six gated slices, each
byte-identical on `bwv1054` seeds 13/3331 (sha1 455d8b90.../de666309...) and
ff'd to master+maurice:

- S1 shared type layer (plan_types/program_types + genre RitornelloPlan)
- S2 emission + verb-surface relocation (emit/replay/render_dispatch/tables +
  the verbs, pure renames)
- S3a **registry inversion** â€” engine-owned `grammar.registry`; the genre
  `verb_registry` registers into it; the shared interpreter imports no genre
- S3b the two real M008 splits (verbs_solo->+verbs_episode; cascade_bars->
  _cascade_lh) -- the checker's logical-statement metric flagged only these two,
  not S13's raw-SLOC list of seven
- S4 the shared engine cluster (program_fit/segments/loader/validate/
  skeleton_lang/bar_interpreter + key_stations->grammar/key_resolver)
- S5a genre model/grid/plan_builder -> verbs/ritornello/; src/ritornello/ removed
- S5b data -> data/grammars/ritornello/ + path constants + doc-drift

BOB (perceptual): nothing to hear that changed. Every slice regenerated
`bwv1054` 13/3331 to a byte-identical `.note` (sha1-gated), so the audition is
the same piece the operator already approved ("3331 is brilliant"). E1 makes no
perceptual claim; acceptance is the operator's ear on an unchanged render.

CHAZ (architectural): the split is real. `bar_interpreter` (shared) now
dispatches over the engine-owned `grammar.registry`; the ritornello verbs
register into it via the entry-point pattern (the model imports `verb_registry`
for its side effect), so no shared module imports a genre -- the crux of S7.2 is
met. Layering: `src/grammar/` is the genre-agnostic core; `verbs/ritornello/`
holds the model + da-capo orchestration + verbs + genre plan/grid. Determinism
preserved exactly (raw `random.Random(seed+1054)` in program_fit, `seed+10541`
in plan_builder, unchanged draw order); the 4/4 metre asserts stay put. Residual
genre-couplings deliberately kept in shared modules to preserve bytes / avoid
import cycles -- SegmentParams + the compass constants (in plan_types/emit) and
the tables arity map -- are the E2 seam, documented in S13's E1-status block.

Out of scope (pre-existing, filed #0153): `bwv1054 --seed 42` fails to compose
(RH pitch 87 above compass at bar 94); reproduces on the pre-re-home baseline,
not a regression -- memory had wrongly listed seed 42 as clean.

Deferred to E2 (matches the task's "byte-identical E1 then generalise E2"):
N named parts + performance block, bar_length metre threading, and the
`data/genres/` bridge (ResolvedBrief.grammar + get_grammar + base.render_body
dispatch) -- dead scaffolding until a second grammar exists.

## 2026-07-11 (12:55) — Fortspinnung plan-first split (tower plan/render; S7 first step)

ï»¿Split the fortspinnung tower into a PLAN phase and a RENDER phase so the registry
seams plan cheaply and render once -- the operator-directed "plan-first split
only" (the byte-safe endpoint of the genre_taxonomy.md S7 "two figuration
planners" convergence). On s/fortspinnung-planfirst.

WHY: FortspinnungModel was the sole model that composed the whole prelude up front
and REVERSE-ENGINEERED a FormalPlan from the finished events -- render_tower ran
the full composition up to 4x per piece (resolve_total_bars, plan_spine,
build_sections, render_body), agreeing only by A005 determinism; the grid was
cosmetic (events_to_notes read it for a degree label only) and the notes were
copied verbatim. That inverts the codebase invariant "plan precedes render; render
reads the plan; only render_body renders notes."

WHAT:
- figuration/fortspinnung/tower.py (new): TowerPlan dataclass + render_full_prelude
  (render_prelude + vordersatz_fill; asserts rendered end == plan-predicted end).
- figuration/fortspinnung/full_prelude.py: plan_full_prelude (plan half -- form/
  lock/tour/gated-head/compile + timing, no render); compose_full_prelude now =
  render_full_prelude(plan_full_prelude(...)), byte-identical for its ~15 callers.
- figuration/fortspinnung/period_cadence.py: close_end (one source of the close's
  span, so length is plan-derivable without a render).
- composition_model/fortspinnung_plan.py: render_tower/TowerRender -> plan_tower ->
  TowerPlan + render_tower_notes; emergent_total_bars now render-free; compose_tower
  kept as a one-shot compat shim (test-pinned).
- composition_model/fortspinnung_model.py: resolve_total_bars/plan_spine/
  build_sections call the cheap plan_tower; only render_body calls render_tower_notes.

RESULT: whole-tower recomposition 4x -> 1x per piece; plan precedes render; grid
upstream of the notes; the determinism-crutch for the render replaced by an
explicit end cross-check. BYTE-IDENTICAL (SHA-256 over 4510 tower events across
C/Am/G/Em x seeds 42/43 and 2248 pipeline notes across C/Am x 42/43).

VERIFY: byte-identity PASS; lawcheck clean (M008/A009) on all touched+new files;
170 targeted tests pass (145 fortspinnung/prelude/composition_model + 25 driver/
compose); validate.py OK. compose fortspinnung C/42 -> 537 notes, 27 bars, 0 shared
cadences, 70 grid slots (unchanged; the 179 traced-not-raised faults are
pre-existing -- identical notes+plan -> identical checker output).

NOT DONE (deferred, filed as finding 0152): the full convergence -- folding the
tower's chord-grained PlanStep planner into the figuration form's bar-quantised
FigurationSpec planner (needs new shared domain vocabulary; the balloon Phase 1
refused; risks the ear-approved sound). genre_taxonomy.md S7 updated.

BOB (perceptual): nothing to hear -- the render is byte-identical to the ear-
approved fortspinnung_C_42; same tour, same perpetual 16ths, same 2.5-voice fore-
statement, same ta-da-DAAH close. An architectural refactor, not a musical change.

CHAZ (architectural): the reverse-engineering is gone. Planning precedes rendering
(A008): the three planning seams read length/journey/grid off a cheap plan and only
render_body renders. One tower composition per piece, not four; the grid derives
from the plan, not the render; the plan-vs-executor end agreement is asserted, not
trusted. The tower keeps its own chord-grained plan (still a second planner beside
the figuration form's -- 0152), but is no longer a black box back-filled by the wrapper.

## 2026-07-10 (15:45) — Remove timeline sidecar; ensemble in publish name + --index slot

Two operator-driven publish changes (2026-07-10).

1. fix(annotation): REMOVED the operator-timeline sidecar. Operator: ".timeline.txt
   serves no purpose, suppress it" -- now that annotations engrave into the PDF
   (.ly), the sidecar was redundant. Excised the whole view (not gated): deleted
   build_timeline.py; dropped TimelineRow + Annotation.timeline (model), the
   build_timeline call (build), timeline_text (render), the `timeline` param +
   file-write (engrave), the timeline arg (driver_outputs), the copy + arg
   (score_pdf). annotation.md S8 marked REMOVED + implementation summary updated.
   Tests: annotation_engrave now asserts NO .timeline.txt in EITHER mode
   (falsifiable); CheckTimeline dropped; sink constructor arg dropped. 174
   annotation/notation tests pass.

2. feat(publish): the bundle name now carries the ENSEMBLE and the index can be
   chosen. Operator wanted the florence minuet at 005_Minuet_D_Major_Florence
   (the manual rename was the wrong procedure). naming.piece_stem appends
   `_{Ensemble}`; publish_piece/_allocate_bundle take an `index` override that
   REFUSES a taken slot (auto next-index otherwise); compose.py gains `--index N`
   (single-seed). Tests: stem+ensemble, explicit-index honoured + refuses-taken +
   auto-bumps. 19 publisher tests pass.

Next: integrate, then re-publish the florence minuet with the correct procedure:
compose.py <brief florence> --publish --index 5 --seed 3331 --tempo 138 --bars 25
-> publish/005_Minuet_D_Major_Florence (25 bars, PDF-annotated, clean MXL, no
.timeline.txt).

## 2026-07-10 (15:08) — Bind harpsichord ensemble to the fantaisies -> publishable, NNN_-numbered

Operator: "bind the harpsichord ensemble and number them" (the published minuet
folder lacked the NNN_ prefix).

ROOT CAUSE of the publish blocker: publisher/publish.py requires brief.ensemble (no
default-instrument render since FluidSynth retired), but `ensemble: harpsichord`
failed COMPOSE -- scoring_from_ensemble routed every ensemble through
scoring_from_forces, which rejects the harpsichord (ONE instrument, TWO hand
actuators) as a multi-actuator "forces voice". This was already fixed on master by
commit cd28e08 ("score a single-keyboard ensemble as the harpsichord pair"), but
s/fantaisie was branched off master BEFORE cd28e08 landed (13:05 today), so my branch
lacked it -- and cd28e08 also introduced a new driver_capability module my branch
doesn't have, so a surgical file-checkout broke on the import.

FIX: re-implemented cd28e08's keyboard branch in this branch's driver_scoring.py,
self-contained (a local _instrument_actuator_count reading the instrument YAML, no
driver_capability dep): a binding whose every voice names one multi-actuator
instrument scores through harpsichord_scoring (the keyboard pair = the no-ensemble
default). Plus a resolver refinement (brief_resolver_instrument._instrument_is_keyboard):
a keyboard ensemble does NOT populate forces, so the subject generator's compass clamp
never sees the harpsichord as a forces voice (belt-and-suspenders for the imitative
canon). Bound `ensemble: harpsichord` on all 4 fantaisie genres.

RESULT: all 4 compose with the ensemble, 0 errors, BYTE-IDENTICAL .note to the pre-
ensemble versions (keyboard scoring == default -- binding changes nothing composed,
only enables publishing). `--publish` now works and numbers them:
  001_Fantaisie_moto_F_Major, 002_Fantaisie_cantabile_F_Minor,
  003_Fantaisie_canon_D_Minor, 004_Fantaisie_dacapo_F_Major.
Tests: 85 pass; the 1 failure (ensemble_mix check_harpsichord_seats...) is PRE-EXISTING
(stale test: expects bass -2.5 dB, harpsichord.yaml is -6.0) -- fails with my changes
stashed too, unrelated.

NOTE: the operator's publish/minuet_circle-of-fifths_D (no NNN_) was NOT produced by
publisher/publish.py (which always prefixes NNN_ via piece_stem) -- its genre_label_key
shape matches no code path in the tree; source unidentified.
BRANCH NOTE: s/fantaisie is behind master (cd28e08 + driver_capability etc.); a full
master merge is needed before integration.

## 2026-07-10 (13:43) — Refine (galant pulse cantabile) + full da-capo ternary fantaisie

Operator: "refine and then full da-capo." Both done.

REFINE -- the cantabile galant throb. The melody-core bass was a thin one-note-per-
strong-beat line; grammar S4 (No.13) calls for a repeated-quarter-note chordal bass.
Added `_emit_bass` in melody_core/melody_bass.py: env-gated (SERENDA_CANTABILE_CHORDS=1)
it RE-STRIKES the same consonant bass root on every beat (a pulse) -- no new pitch, so
no new dissonance. Minuet byte-identical (env off). Cantabile re-rendered F minor /
tempo 138 with the pulse: 93 notes, 0 errors (7 cosmetic wide-spacing warnings at the
melody's arch-peaks). moto + canon left as-is (liked/settled).

FULL DA-CAPO -- fantaisie_dacapo, the whole-piece ABA' form (grammar S9). Built on the
`sectional` model + a NEW `da_capo` brief knob (domain_brief + brief_resolver +
sectional.plan_spine override): when set, the sectional model hand-builds a
home | excursion | home key journey at ~0.4/0.6 (constants _DACAPO_A_FRACTION), so two
~40% toccata frames flank a ~20% middle. idiom bariolage -> the sectional palette makes
the sections bariolage / chordal / bariolage = A B A'; the running texture RETURNS home
for A' (a recomposed da capo). continuous_flow -> ONE final cadence; sections cut by
TEXTURE-CLIFFS not cadences (grammar S9). Verified: A bars 1-12 (F bariolage) / B 13-18
(C=dominant chordal block) / A' 19-30 (F bariolage return) / final PAC b32. 0 errors.
Caveat (grammar S9.7, genre S1): authentic middle ACCELERATES (32nd->64th); engine
currency fixed at 1/8, so B contrasts by TEXTURE (chordal) not speed -- the fast-slow-
fast chordal-middle variant (authentic, 5/25). A true medial-seam cadence + accelerating
middle are the next refinements.

== Bob (perceptual) ==
CANTABILE now breathes as an aria: a chord pulses under the sung F-minor line on every
beat instead of a bare held bass -- fuller, more galant.
DA-CAPO is a whole fantaisie at last: the bariolage toccata spins, drops into a firm
block-chord panel in the dominant, then the running figuration comes back home and drives
to the close -- you hear the ABA' arch, not just an opening.

== Chaz (architectural) ==
Two new genre knobs, both clean D016 knobs defaulting off (existing genres byte-
identical): SERENDA_CANTABILE_CHORDS (env, the pulse) and `da_capo` (brief, the ABA'
spine). fantaisie_dacapo reuses the sectional model + the bariolage family wholesale; the
only new code is the ~25-SLOC plan_spine override + the pulse helper. Regression clean:
fantasia (sectional, no da_capo) 0 err/0 warn unchanged; minuet (melody-core, no pulse)
byte-identical; 57 sectional/model/resolver tests pass. Four genres now: three sections +
one whole-piece form.

## 2026-07-10 (13:25) — Telemann fantaisie WHOLE-PIECE FORM analysis folded into grammar

Operator: "analyse the full pieces and fold into the grammar." Done.

CONTEXT / bug the operator caught: extract_features.py wrongly claimed the input was
the .note samples "never the corpus DB". Fixed -- it now reads gestures/corpus/
telemann.db directly (SQL), reproducing the opening features exactly (--limit 128) and
reading full pieces (--limit 0). While fixing it I found the corpus DBs were REBUILT to
full depth at 11:55 today (telemann.db 1.38MB opening-extract -> 20.5MB full pieces;
corelli/handel/pachelbel/purcell/rameau/vivaldi too; bach/scarlatti already full). My
earlier "128-note cap" was correct for the DB at session start; it now has full pieces.

FORM ANALYSIS (form_digest.py -> a windowed texture/tonal/return digest per piece; a
34-agent workflow: profile 25 forms -> cluster -> 4 lenses -> adversarial verify;
form_result.json). Folded into telemann_fantaisie_grammar.md as a new S9 "Whole-piece
form" (S1-8 stay the opening/head grammar).

Key findings:
- ONE metre per piece (no time-sig changes); sections are cut by a CURRENCY CLIFF (note-
  value jump) + register + homorhythm, NOT metre/tempo. Master parsing rule.
- 5 form types: A da-capo ternary toccata ABA' (10/25, DOMINANT); B fast-slow-fast
  (5/25, the only real tempo contrast, longest pieces); C ritornello/rondeau (3/25);
  D through-composed toccata, no head return (4/25); E rounded/recapitulatory binary
  (3/25).
- Telemann SIGNATURE: the contrasting middle usually ACCELERATES (32nd->64th display),
  the inverse of the galant slow-middle. Plus carrier-swap development, monothematic
  Fortspinnung as the SOLE engine, a near-metronomic ritornello period.
- The full pieces VALIDATE law D017: most "arrest" windows are textural sparsenings, not
  cadences; real interior cadences are rare and structural (one MedialSeamCadence at the
  A|B seam, DominantPillarRetransition, the final). Continuous flow confirmed at whole-
  piece scale.
- Head-return (da capo) lands late, frac ~0.56-0.77. da-capo RETURN vs ||: :|| repeat
  carefully distinguished.

GENRE IMPLICATION (grammar S9.7, genre doc S1): the 3 genres model the OPENING/A-section
only -- a real fantaisie is ABA' multi-section. Honest follow-up: a sectional/da-capo
fantaisie on the `sectional` model (A . accelerating middle . head-return . final) with
ONE MedialSeamCadence at the seam (D017 idiomatic exception) and continuous_flow else.
Not built -- flagged as the next step.

New annex tools: form_digest.py, form_workflow.js, form_result.json. extract_features.py
rewritten to read the DB (+ --limit).

## 2026-07-10 (12:04) — Fantaisie iteration: bariolage variety, law D017 (continuous flow), faster cantabile

Operator audition round 1 feedback folded in.

1. LAW D017 (laws.md) -- promoted the no-interior-cadences ruling: interior
cadences only where idiomatic/called-for (mark a modulation), must be light and
not break the flow; a continuous genre inserts zero. Enforced by a new genre knob
`continuous_flow` (ResolvedBrief -> brief_resolver -> base.plan_spine ->
plan_cadences `continuous=`, skipping all interior candidates). Default False, so
existing genres are unchanged (invention 3 cadences, minuet 2, prelude/toccata 3 --
verified). moto + canon now show 1 cadence (final PAC only).

2. MOTO VARIETY -- operator: "excellent but a bit boring, just repeated scales".
Root cause: the scalar family cycles ONE fixed contour/bar and must stay pure
stepwise (idiom_fingerprint >=0.55 steps, shared with fantasia). Built a NEW
`bariolage` idiom + figuration_bariolage.py family (79 SLOC): rotates 6 figures/bar
(arches, broken-triad spin, turning run, + two bariolage axis figures = the "2.5
voices" the operator asked about). Consonant + parallel-clean by construction (two
import asserts). Answered the 3rd/5th question: parallel 3rds/6ths legal, parallel
5ths are forbidden -- the safe 2.5-voice is a STATIC axis-drone (bariolage), not a
parallel fifth.

3. CANTABILE -- melody-core variant re-rendered at tempo 126 (was "far too slow" at
98).

Delivered .mid + .flac for all three to D:/Downloads (operator: "output the .mid as
well").

== Bob (perceptual) ==
MOTO now breathes: each bar takes a different shape -- a scale arch, a broken-triad
roll, or a bariolage where one repeated tone rings against the moving line -- and it
spins on without stopping until the single final close. Far less repetitive; the
harpsichord's reiterated axis gives it body.
CANON spins its two voices continuously, modulating without a single mid-piece stop,
one final cadence.
CANTABILE (melody-core, 126) moves now instead of dragging -- a singing line over the
bass.

== Chaz (architectural) ==
Composition clean: moto 278 notes / 0 err / 3 warn (wide spacing near the final bar
-- a high bariolage figure, warning tier), canon 368 / 0 err / 7 warn, cantabile 69 /
0 err. 98 targeted tests green (idiom_fingerprint now passes -- scalar reverted to
pure; cadence_planner/vector_resolver/brief_resolver/composition_model all green).
The bariolage family reuses the held-bass span frame verbatim; the only new surface is
the idiom registration (4 lines across 2 constants files + legality + the dispatch
map). continuous_flow is a clean D016 big-knob. Regression: 4 existing genres keep
their budgeted cadences.

## 2026-07-10 (10:39) — Telemann TWV33 fantaisie analysis + 3 distinct fantaisie genres

Data-driven analysis of Telemann's 36 keyboard fantaisies (TWV 33), then three
very distinct fantaisie genres built from it. Analysis technique modelled on
bwv1054_grammar.md. Corpus DB holds opening extracts only (<=128 notes), so this
is an opening/head-grammar analysis. Deduped the 51 TWV33 entries to 25 distinct
works (two MIDI encodings per fantaisie; picked the 2-track encoding). A workflow
of 35 agents profiled all 25, clustered 5 archetypes, mined vocabulary under 5
lenses, surveyed reuse, and adversarially verified the 3 picks against raw notes.
Docs: telemann_fantaisie_grammar.md, telemann_fantaisie_genre.md, annex in
telemann_fantaisie_analysis/. Zero new model/render code: 3 genre YAMLs
(fantaisie_moto/cantabile/canon) + 1 `fantaisie` occasion in legality.yaml.

== Bob (perceptual) ==
Three pieces an ear cannot confuse.
MOTO (F major): a bright, tireless right hand spinning scalar arches over a slow
held bass -- a running toccata that trots cheerfully; the eighth-note grid keeps
it a canter, not a gallop.
CANTABILE (C minor): a stepwise sighing tune -- down from the tonic 1-b7-b6-5 --
arching to a high C over a sparse slow bass; genuinely singing, but the
accompaniment is thin (single tones, no chordal throb), so it reads as an
unaccompanied arioso rather than a full galant aria.
CANON (D minor): the right hand announces a subject alone, the left answers an
octave below a bar later -- you hear the two voices chase each other; graver,
learned; a few rough moments where the hands cross and rub.

== Chaz (architectural) ==
Three archetypes from the TWV33 opening taxonomy, each realised on a DIFFERENT
composition_model (figuration / periodic / imitative), so the distinctness is
structural, not cosmetic. Reuse is total: FigurationModel+scalar,
PeriodicModel+gait, ImitativeModel+dialogue, all pre-existing; the delta is 3
genre YAMLs + one legality occasion row (new French `fantaisie`, separate from the
English sectional `fantasia`, zero regression). Composition clean: moto 262 notes
0 warn, cantabile 88 notes 0 warn, canon 322 notes 6 warn (voice-crossing /
spacing / exposed-2nd blemishes from the octave answer in two voices -- warning
tier, not errors). Two structural compromises, both documented as deferred
findings: (1) the cantabile's repeated-block-chord galant accompaniment is not
emitted by any existing family (periodic's light bass is the baseline; ~50 SLOC
enhancement deferred); (2) the authentic 2/4 of Nos 3/26 is blocked by a missing
cadence-template bucket AND imitative km-rhythm coverage, so moto/cantabile/canon
all run 4/4. The strongest Telemann dialect fingerprint -- the carrier-swap relay
with migrating axis -- was deliberately NOT among the picks (a running-figuration
sibling; would narrow the three-way contrast) and is the natural v2 (a bariolage
figure family). Rendered to D:/Downloads via reaper_render --ensemble harpsichord
for audition.
## 2026-07-10 (14:37) — Harpsichord4 left-hand seat -3 dB (vordersatz is the first 4-voice render)

Follow-up in the same session: restored the harpsichord LEFT-HAND seat for the
4-voice render. The fill makes the vordersatz the first 4-voice keyboard piece, so
it renders through data/ensembles/harpsichord4.yaml -- which (git-confirmed) was
created without any level_db seat and never got one, while the LH seat the operator
set yesterday lives only in the 2-voice harpsichord.yaml (-6.0). So the 4-voice LH
played at full 0 dB (too dominant). Seated voice 1 (the bass) at -3.0 dB -- the
operator's ear verdict for this fuller texture (the inner fill tones mask the bass,
so it needs less trim than the 2-voice -6.0). Re-rendered A/43 + C: operator
approved (-3 dB good; commit & integrate everything).

## 2026-07-10 (14:20) — Retire scalar instrument_profile; per-voice leap+breath from the instrument YAML

Operator report: a florence (recorder+viol) minuet's .brief said instrument_profile.name: harpsichord, and its max_leap/requires_rest/breath_unit were genre-authored keyboard defaults. Retired the scalar InstrumentProfile (finding 0149).

Physical facts now live per voice in the instrument YAML actuator: 16 wind instruments gained requires_rest+breath_unit; Instrument/VoiceCapability carry them (leap was already physical_max_leap). Breath enforced by forces.breath.apply_breaths (deterministic pass that releases a note early to open a rest when a wind line overruns breath_unit); physical leap enforced by the checker's new physical_leap fault (keyed to VoiceCapability.max_leap, inert on real instruments, rejecting fixture). Annotation header Instrument row now reads the binding (florence / forces consort / harpsichord), never a mislabel; .brief no longer carries an instrument_profile block.

M008 split: _capability_fields -> driver_capability.py; _validate_breath extracted in the schema loader. Docs updated (grammar, domain, brief_resolver, playability S10, annotation, planner_architecture, subject_architecture, Tier3 examples). Tests green (318 + 160 targeted); lawcheck clean on all touched src. Ear-gated: rendered to D:\Downloads\minuet_florence_breath\ for audition before merge.

## 2026-07-10 (14:13) — Vordersatz voice-leading debt closed (broken-bass + fill parallels; #0141)

Closed the fortspinnung Vordersatz voice-leading debt (2 defects surfaced by a
16-combo cross-key sweep) at source. Resolves finding #0141.

**Issue 1 (broken bass parallels the figure).** The arpeggiated static bass and
the running figure both ride the chord's tones, so a bare descent octave/fifth-
doubles the soprano and parallels it (bars 1-2 in G,D,A,F,Bb,Am,Dm; also the spin
body). Fixed in `bass.py`: `render_bass`/`_broken_pitches` now voice-lead every
rung against the lead with the same `is_parallel_perfect_pair` (D013) authority the
walking bass obeys -- `_seat_clear` re-octaves the seat (or, root-position, drops to
another chord tone -- an honest inversion) to clear the chord seam, `_interior_clear`
defers a paralleling descent to another chord tone with an oblique repeat as the
guaranteed-clean fallback. Wired through `bass_engines.render_accompaniment`.
Byte-identical with no lead / where already clean.

**Issue 2 (fill leak in G major).** The inner "fill" voice's seam-sampled veto
missed a parallel across a dropped-chord rest (it sampled the soprano at onset-eps,
not the fill voice's last SOUNDING region). Fixed in `fill.py`: the fill now vetoes
each candidate with the checker's OWN across-rest authority `find_pair_parallels`,
and tries the other triad members (a fuller inner realizer) before omitting -- so
it completes full triads where it can (G now full where it leaked) and honestly
omits (never silences) where it cannot.

## 2026-07-10 (13:14) — No reprises: the dance is performed once (render matches the score)

Operator ruling 2026-07-10: "no reprises." Reverses the earlier "the repeat is
what makes the binary form audible" design.

The periodic (dance) model was the ONLY producer of reprises: binary returned
[(1, mid), (mid+1, total)], so per A004 the .mid/FLAC sounded ||: A :||: B :||
at TWICE the length of the engraved score -- and the notation writers draw no
repeat barline, so nothing in the score showed the repeat (the render/score
mismatch flagged on the published circle-of-fifths minuet).

Fix: periodic.reprise_bars now returns [] -- the dance is performed once, like
the through-composed imitative/figuration/variation models, so .mid/FLAC =
.note = .mxl = .pdf. Verified: a normal binary minuet (C/3331) now reports
reprise_bars == [].

The _expand_reprises / _expand_reprise_labels A004 machinery is KEPT (now inert,
every reprise list empty) -- the sanctioned repeat mechanism if repeats ever
return WITH proper repeat-barline engraving; still unit-tested directly.

Tests: periodic_test updated (every model performs once; the minuet .mid now
EQUALS the composed span, falsifiable against the old 2x); 60 reprise-touching
tests pass (periodic, variation, circle, perf-render label machinery).

## 2026-07-10 (13:04) — Publish circle-of-fifths minuet (florence): keyboard scoring, PDF annotations, reprise fix

Published the circle-of-fifths modulating minuet through the florence consort
(alto recorder + bass viol). Three fixes were needed along the way, all in this
worktree; all integrated to master this close-out.

1. fix(publish) driver_scoring.scoring_from_ensemble: a KEYBOARD ensemble (one
   multi-actuator instrument -- the harpsichord's two hands -- bound to every
   voice) was routed through scoring_from_forces, which rejects a 2-actuator
   instrument, so NO keyboard genre could publish. Now a single multi-actuator
   binding scores through harpsichord_scoring (the keyboard pair). +test
   (keyboard_ensemble_scoring_test.py, falsifiable both ways).

2. feat(publish) score_pdf.engrave_pdf: annotations now engrave into the PDF
   (annotate_lilypond=True) -- plan header + running modulation marks + final PAC
   -- while the MXL stays clean urtext (operator 2026-07-10: "annotations in the
   pdf, not in the mxl"). Verified: PDF Mod x4 + Occasion/Form/Idiom/PAC; MXL 0
   annotation hits.

3. fix(periodic) reprise_bars: the circle-of-fifths minuet returned a whole-piece
   reprise [(1,total)], so per A004 the .mid/FLAC doubled to 50 bars while the
   engraved score stayed 25 -- and the notation writers draw no repeat barline, so
   the render was twice the score with nothing to show it ("bug the size of
   texas", operator 2026-07-10). The modulating tour is through-composed, so it
   now takes NO reprise -- .note = .mid = FLAC = MXL = PDF = 25 bars. Test updated.

Delivered: publish/ bundle (renamed minuet_circle-of-fifths_D) -> D:/Downloads/
minuet_circle-of-fifths_D/ (FLAC ~35s recorder+viol, PDF with annotations, clean
MXL, .note/.mid/.human.mid/.brief/.timeline.txt/.trace). 0 errors; 12 spacing
warnings (recorder-over-viol wide gap, benign). Targeted tests: 34 pass (circle
15, publisher 17, keyboard-scoring 2).

KNOWN GAP (not fixed): the notation writers emit no repeat barlines at all, so
every BINARY minuet's .mid is 2x its engraved score (||: A :||: B :||) with no
repeat sign in the PDF/MXL. Belongs in the LilyPond/MusicXML renderer work.

## 2026-07-10 (12:01) — Corpus full re-extraction + missing reference tables

Fixed two bugs in the baroque corpus extraction and re-extracted the 7
contemporaries (Handel, Vivaldi, Telemann, Purcell, Pachelbel, Corelli, Rameau)
from all.db at full depth.

Bug 1 (reported): build_baroque capped every piece at 128 notes (build_subset's
ROW_NUMBER window). bach/scarlatti are dedicated full DBs, so only the 7
contemporaries were truncated -- whole-piece analysis (build_samples --full)
was impossible for them.

Bug 2 (operator: "add the missing tables"): build_subset never copied the global
lookup tables tScale/tInstrument/tComposer. ensure_vpiece backfilled them FROM
bach.db, but bach.db's own tComposer is a truncated 2788-row table missing
Handel's composer id 2821 -- so the installed DBs had a DANGLING composer link
(join -> empty Surname).

Fix (branch s/corpus-full-extract):
- build_subset: copies the 3 global tables WHOLE from the extraction source;
  n_notes=None => full extract (no cap); recreates explicit indexes so large
  full DBs stay queryable. New falsifiable test build_mini_test.py (6 checks).
- build_baroque: defaults to full pieces (--notes now optional).
- ensure_vpiece: docstring updated -- its job is now the canonical vNote/vPiece
  views; table-backfill is a no-op for current extracts.
- Doc drift fixed in samples/README.md and gesture_design.md.

Re-extraction: build_baroque (full) -> setmetadata -> ensure_vpiece, built in a
temp dir, verified, then swapped into gestures/corpus (old DBs backed up to
scratchpad). All 7 installed DBs: integrity_check ok, full note counts (Handel
64k->1.33M, max 31094/piece), tComposer=2952 (full), composer resolves, vPiece
populated. End-to-end: build_samples --full extracted Corelli "La Folia" at 6872
notes (was 128) with instruments/key resolved.

Tests: build_mini/ensure_vpiece/build_samples/corpus_normalise (18) pass;
lawcheck clean on all edited governed files.

