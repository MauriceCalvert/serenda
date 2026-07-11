# Completed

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

## 2026-07-09 (23:55) — Per-instrument articulation ungated for Sforzando renders + florence recorder/viol tuning

Branch s/publish-outputs. Operator ear-feedback on the florence minuet: "the
recorder needs more tongue attack. the viola needs to be more legato."

DIAGNOSIS (proven). The per-instrument articulation levers -- the mix `fill`
(separation <-> legato overlap) and `velocity_boost` (onset bite) -- were applied
ONLY for a keyswitch-mode target (exordium_perf._apply_keyswitch_phrasing gated on
target.artic_mode == "keyswitch"). Florence auditions target-less, and every
Sforzando patch is velocity/duration mode (no keyswitches), so the ENTIRE
data/humanisation/mix/*.yaml articulation system was inert for these renders. First
proof: editing the recorder/viol fills produced a byte-identical .human.mid. The
vcsl_recorder target file even documented the intent ("legato vs detached comes
from note length + the mix fill") that the code never honoured -- a real gap.

FIX (operator chose "fix the render pipeline"). Played length is a note-LENGTH /
velocity change, not a keyswitch, so it must apply to any ensemble render.
- `_apply_keyswitch_phrasing` -> renamed `_apply_played_length`; dropped its
  `target` param; gate is now `curves is None or mix is None` (applies whenever an
  ensemble mix + articulation labels are present, any target incl. None).
- `_build_render_curves` now carries the articulation LABELS on every path (they
  drive played-length); the dynamic CC stays cc-only and the keyswitch ARMING
  stays gated on the keyswitch target in _build_channel_track (verified
  independently gated), so populating labels never wrongly arms.
- Recorder tongue: data/humanisation/mix/vcsl_recorder_alto.yaml -- shorter fills
  + per-label velocity_boost (legato 0.52/+8, non_legato 0.35/+8, tenuto 0.72/+6,
  default 0.35). Viol legato: data/ensembles/florence.yaml duck default_fill
  1.02 -> 1.15 (overlap -> mono legato glide), staccato 0.55 -> 0.62.

BLAST RADIUS (bounded, verified). Only renders composed WITH an explicit
`ensemble:` binding are affected. The approved harpsichord audition (`--genre
minuet` -> no compose-time ensemble mix) is BYTE-IDENTICAL pre/post-fix (proven) --
no re-listen needed. The recorder mix is shared by every alto-recorder ensemble
(no per-ensemble LEAD override exists), so baroque_recorder_duo gets the tongue
tuning too (operator accepted the global recorder change).

BOB (perceptual, pending operator audition). Florence now differentiates the two
voices' articulation for the first time: the alto recorder speaks with clear
separation and a firmer onset (fill applied at ~0.52 vs its former full length),
the bass viol overlaps its notes into a legato glide (0 -> 11 overlaps). The
harpsichord is untouched.

CHAZ (architectural). The mix articulation was wrongly coupled to the keyswitch
target; the fix decouples played-length (its true nature is target-independent).
Keyswitch arming + dynamic CC remain target-gated; the bare keyboard corpus path
(no ensemble mix) stays byte-identical (guarded by check_no_mix_leaves_lengths_
untouched + check_no_curves_leaves_lengths_untouched). A005/A008 intact (render
edge, past the engraving boundary).

VERIFICATION. Recompose florence -> recorder dur 0.73 -> 0.46 beats, vel up, viol
overlaps 0 -> 11; note-on counts identical (composition unchanged). Harpsichord
.human.mid byte-identical pre/post-fix. 357 targeted tests green (perf_render, mix,
writer, exordium, driver, humanise, notation, annotation, compose_output);
lawcheck clean. Docs updated (render_mix spec + model, compose_pipeline .md/.html,
perf_render docstrings). Rendered to D:/Downloads/minuet_circle_of_fifths_C_seed42_
florence.flac -- AWAITING OPERATOR AUDITION (ear-gated; the fill/boost numbers are
a first pass, dial-able).

## 2026-07-09 (22:58) — Output policy: annotations to .ly only, PDF by default, no .humanise.json

Branch s/publish-outputs. Reshaped the output-artifact set for BOTH the compose
CLI path and the publish path (operator 2026-07-09).

WHAT CHANGED
- Annotations engrave to the LilyPond .ly ONLY. The MusicXML annotation sink
  was removed at source (MuseScore choked on the in-score rehearsal marks /
  analysis lyrics): dropped `annotate_musicxml` from `engrave_score`, deleted
  `src/output/annotation_mx.py`, and unthreaded its lyric/mark plumbing from
  `musicxml_writer` / `mx_measure` / `mx_note`. The .mxl is now unconditionally
  clean urtext; the .ly keeps its plan header + boundary marks.
- PDF is a default output, overridable with --no-pdf. New shared edge helper
  `src/output/pdf_compile.py` (find_lilypond + compile_pdf, compiles through a
  '#'-free temp stem so a sharp home key never reaches LilyPond). `compose`
  gained a `pdf` flag; `driver_outputs` compiles the engraved .ly -> <stem>.pdf.
  CLI `--pdf/--no-pdf` (default True); `compose_run` threads it to batch AND
  publish. The publisher's `score_pdf` now reuses `compile_pdf` (A007 DRY).
- The replay .humanise.json is no longer in the default output. Gated behind a
  `write_sidecar` flag (default off) through compose -> _write_outputs ->
  _write_performance_render; the sidecar is still built in memory to drive the
  performance render, so .human.mid is unchanged. The lab (its only consumer,
  shadow_runner) opts in with write_sidecar=True, so the intensity slider still
  works.
- MusicXML ships ONLY as compressed .mxl (already true; verified no plain
  .musicxml is ever written). .trace unchanged.

BOB (perceptual). The music is untouched -- same notes, same .mid / .human.mid
render -- so the piece sounds exactly as before; nothing to re-audition. The
gain is legibility: the .mxl opens cleanly in MuseScore now, and a printable
PDF drops out of every engraved run.

CHAZ (architectural). The annotation-into-MusicXML path is removed, not gated
behind a fallback, so the .mxl cannot regress to an unimportable state. PDF
compilation lives in one shared edge helper consumed by both paths (A007);
layering holds (driver_outputs / publisher -> output.pdf_compile, never
upward). The sidecar suppression is a real opt-in, not a deletion -- the lab
keeps its capability. A005/A008 intact: PDF and sidecar are edge IO past the
engraving boundary; the .note is byte-untouched.

VERIFICATION. `compose --genre minuet --annotate` emits .note/.mid/.human.mid/
.mxl(clean)/.ly(annotated)/.pdf/.timeline.txt/.trace and NO .humanise.json / NO
.musicxml; `--no-pdf` drops only the .pdf. 141 targeted tests green
(annotation, notation, mx, driver, compose, publisher, lab, new
compose_output_flags). lawcheck clean on every touched file. Docs updated
(annotation.md, publisher docstrings, engrave/driver docstrings).

OPEN. PDF-by-default is a no-op when notation is NOT engraved (a bare `compose
--genre X` with no --annotate / SERENDA_NOTATION writes no .ly, hence no PDF).
Flipping notation itself to default-on is a separate, larger change and was not
in scope. Awaiting operator commit approval.

## 2026-07-09 (22:16) — Circle-of-fifths modulating minuet (EAR-APPROVED) + gentler harpsichord left hand

Two ear-approved pieces of work on s/minuet-modulating, both auditioned on the
current house harpsichord (VCSL Flemish Full, Werckmeister III / A4=415,
reverb-on, -3 dBFS) and APPROVED by the operator 2026-07-09.

1) CIRCLE-OF-FIFTHS MINUET (env-gated SERENDA_PERIODIC_CIRCLE_OF_FIFTHS=1). The
periodic model swaps its binary I->V || V->I spine for a CONTINUOUS modulating
one: the gait tune spins DOWN the circle of fifths (subdominant chain) out N
areas (SERENDA_PERIODIC_CIRCLE_STEPS, default 3) then home, ONE final PAC, NO
interior cadences (2026-07-06 flow on the dance). Each key SEAM gets a subtle
V->I arrival: harmonic_planner_dominant._apply_seam_tonicisation re-keys the last
bar of each outgoing area to the incoming key's dominant (tonicise_key_seams,
opt-in, every other genre byte-untouched). D/seed3331/24bars -> D->G->C->F->D,
seams at bars 5/10/15/20, key_corr 0.841, 0 err/0 warn. New continuous invariant
validator (plan_invariants.validate_periodic_continuous_invariants) + 16-test
suite.

2) GENTLER HARPSICHORD LEFT HAND (operator: "left hand a bit overpowering, a tad
gentler"). Root cause: the keyboard audition path (reaper_render --ensemble
harpsichord, target-less) emits NO lead/duck level ride, and the Sforzando
harpsichord ignores velocity -- so both hands rendered at unity VOLPAN, zero
per-voice differentiation. Fix: a NEW static per-voice `level_db` seat on the
ensemble (sibling of pan/send), applied at the render edge as the VOLPAN volume
(10**(db/20)). A005-safe (render-only, on EnsembleMix not EnsembleBinding).
harpsichord.yaml voice 1 (bass) = -2.5 dB -> VOLPAN 0.7499. Threaded
EnsembleVoice->EnsembleMix.levels->VoiceTrackSpec->_set_volpan; dB bound reuses
the mix envelope [DUCK_DB_MIN, LEAD_DB_MAX]. Falsifiable tests: attenuation test
(fails against the old hardcoded unity), out-of-range + bool rejection, a
harpsichord-seat assertion. render_mix.md S5.3 updated. Blast radius: all
keyboard genres through the harpsichord ensemble (generally-good default).

Branch ff'd onto master (picked up the ritornello key_stations M006 fix + the
Flemish-Full/reverb render pipeline). 70 targeted tests pass.

## 2026-07-09 (22:14) — ritornello: keys.py -> key_stations.py (M006 filename-uniqueness fix)

Master (via the bwv1054/ritornello merge, 46c827d) shipped a SECOND `keys.py`
under src/ (`src/ritornello/keys.py` alongside the pre-existing
`src/figuration/fortspinnung/keys.py`), violating M006 (filename uniqueness) and
FAILING `tests/key_journey_resolver_test.py::check_filenames_unique` on a clean
master checkout.

Fix: `git mv src/ritornello/keys.py src/ritornello/key_stations.py` (a tracked
rename, 0 content change -- the module derives the concerto tour's key STATIONS
and resolves program-table key symbols). Updated the 3 importers
(composition_model/ritornello.py, ritornello/program_loader.py,
ritornello/program_segments.py) and 2 stale doc references (a module docstring +
docs/Tier3_Design/bwv1054_genre.md). The older fortspinnung/keys.py is left as-is.

Tests: check_filenames_unique + ritornello_test + ritornello_tables_test = 36
pass; bwv1054 composes end-to-end (144 bars, 0 errors). Spawned from a task chip
during the minuet-modulating session.

## 2026-07-09 (16:17) — Ritornello dialect extracted to data/ritornello/ (byte-identical)

Refactored the ritornello Form package so the BWV-1054 dialect lives in data/ritornello/ and src/ritornello/ is a reusable concerto-allegro machine. cells.yaml (verb vocabulary, arity-validated), skeletons.yaml (chord-row fragments + per-kind recipes; dumb part language: names/params/repeats), program.yaml (ranges table = draw+walk order, odd-delta set, rung ladders, ordered A/B entries; bar counts derive from composed skeleton span sums), bar_programs.yaml (per-recipe verb scripts run by a generic bar-cursor interpreter over a dict verb registry, A001). harmony_a/harmony_b deleted; program/program_segments/render_dispatch rewritten as thin consumers; SEGMENT_KINDS closed set replaced by load-time kind-has-recipe+bar-program closure (program_validate). Loaders are defensive and falsifiable (13 new E007 checks in tests/ritornello_tables_test.py). BYTE-IDENTICAL gate passed: G/42, D/13, D/3331 .note files diff empty vs pre-refactor references. 51 tests green; lawcheck exit 0 on all touched files; all new modules <= 76 SLOC; YAML <= 216 lines. Docs updated in the same change (bwv1054_genre.md S3+S6, composition_model_registry.md). Staged on s/bwv1054, awaiting operator approval to commit.

## 2026-07-09 (15:20) — Harpsichord voicing settled: VCSL Flemish Full (8'+4') + render normalize

After a French/Italian/English/Flemish A/B (operator ear), the canonical keyboard
voicing is VCSL "Harpsichord, Flemish - Full" (8'+4'): publisher/fx_sources/
harpsichord.rpp now holds that project; reaper.yaml trimmed to the single
harpsichord fx_source; trial ensembles/mix/rpp scaffolding deleted. Also:
diagnosed the earlier "soft / struck not plucked" complaint -- the Sforzando
harpsichord ignores velocity entirely (three velocity levels rendered
byte-identical), so it was the sample + a quiet render, not the humanisation
window. tools/reaper_render.py now peak-normalises every render to -3 dBFS
(REAPER's native RENDER_NORMALIZE proved unreliable via -renderproject);
numpy/soundfile added to requirements (render edge). Render-layer only; no notes.

## 2026-07-09 (15:20) — Finding 0144: invention episode dissonance fixed (whole-span uncross)

Finding 0144 (medium) implemented on s/ly-crossstaff-voicexx. Operator flagged
invention seed 11 "full of ugly dissonances"; .note analysis showed the cause is
the two hands crossing mid-figure in the episodes, producing tight crossed
seconds the checkers spare (legal accented passing tones). Fix: the opening-only
seed uncross became a whole-span uncross (_uncrossed_opening_knots ->
_uncrossed_span_knots), testing every follower knot against the leader's realised
line, not just the downbeat. Tight-second density dropped (seed 11: 7->4, strong
3->1); ear-approved. 410 episode/solver tests green + new mid-span falsifier.
Notation-only companion under 0143 (_destination_free). Part of approach C.

## 2026-07-09 (12:17) — Genre bwv1054: ritornello Form (6th model) built from verified BWV 1054/i grammar

Full-cycle build on s/bwv1054. ANALYSIS: extracted 8 full-depth .note witnesses
from bach.db (BWV 1054/i target + 1042/i original + 1052/1053/1055/1056/1058
first movements + Italian Concerto); 19-agent verified analysis (5 lenses on the
target, each adversarially spot-checked against the raw rows; 7 sibling
profiles; synthesis dossier; completeness critique with 15 gaps, all ruled).
Distilled to docs/Tier3_Design/bwv1054_grammar.md (da-capo A B A-prime frame,
five-limbed ritornello H T | F1 | M*3 | C | Y P P K Z, beat-3 landings with
universal elision, falling-third motor entry, mediant-minor far point +
third-relation splice, texture-state machine mined from Bach's own harpsichord
part: LH 100% monophonic, RH 95%). Raw reports archived in
docs/Tier3_Design/bwv1054_analysis/. DESIGN: bwv1054_genre.md -- genre =
(occasion concerto, form ritornello, idiom seed-drawn broken_chord/scalar);
new 6th Form model (sectional has no material recall; cadence budgeter demotes
the frame's pillars); directly-built sub-bar HarmonicGrid (half-bar applied-
dominant chains, dim7 plateaus, all sharp-side warrants); ONE engine cadence
(final PAC), interior landings renderer-owned + elided (house flow rule).
BUILD: src/ritornello/ (19 M008-modules) + RitornelloModel + legality.yaml
concerto occasion + data/genres/bwv1054.yaml; plagiarism gate
(tools/plagiarism_scan.py, interval n-gram scan vs the witness corpus,
unique-source criterion, falsifiable fixtures). VERIFIED: seeds 42/G, 13/D,
3331/D + total-bars=150 all compose 0 errors; byte-identical determinism;
repetition gate clear; lawcheck clean; 9 new + 51 existing targeted tests
green. BOB->CHAZ: Bob's five ranked problems -> fixed in-session: degree-6
close-anchor bug (every Z landed on a sixth), R5 note-identical internal
replay (now re-elaborated: inverted drum, permuted bass answer, shifted
cells), echo twin-bars, crest/LH unison collision, cross-beat dotted sighs in
Y; filed 0148 (ending seam cliff + thin engine close; renumbered from 0144 on integration -- collided with the invention-episode 0144), 0145 (no tied
suspensions), 0146 (B7 paragraph rhetoric, audition-gated), 0147 (writer
%.4f duration precision). Renders: D:/Downloads/bwv1054_{G_42,D_13,D_3331}
.flac (REAPER harpsichord chain). Awaiting operator audition + commit
approval.
## 2026-07-09 (12:55) — Reverb: shared convolution room (St Margaret's IR) + --reverb

Wired a shared convolution reverb bus into the REAPER render and a --reverb
toggle through compose. IR = St Margaret's Church (NCEM, York), W-omni, RT60
~1.5s, CC BY 4.0. Per-voice `send` = apparent depth; single-bus invariant
enforced. reaper.yaml reverb_bus now resolves repo-root-relative like fx_sources.
--reverb/--no-reverb threads compose -> publish -> render_flac -> reaper_render
(default on; dry when off). Harpsichord room ear-tuned to send 0.25 (operator
A/B'd 0.22/0.25/0.26/0.30). SW_HIDE hides the headless render window. New guide
docs/Tier5_Guides/reverb_setup.md. 43 targeted tests pass.

Bob: the room reads clearly on spaced material -- chords bloom, the final chord
decays ~1.7s into silence, a believable church; no slap on the harpsichord
attacks; wet plainly nicer than dry. Gentle at 0.25 (-4.7 dB).

Chaz: one aux bus, single-instance invariant asserted; depth is data (send in
[0,1]) flowing planner-free (EnsembleMix.sends -> AUXRECV), so reverb cannot
perturb engraved notes. Deterministic convolution past the engraving boundary
(A005/A008). reverb_bus resolution unified with fx_sources; render launch via
STARTUPINFO/SW_HIDE.

## 2026-07-09 (12:36) — Vordersatz fill = a knob (none/third/triad), default triad

Operator: "much fuller with the fifth, good, but it should be a knob because it
changes the feel quite a lot." Made the inner fill a form knob.

`vordersatz_fill` (PreludeForm field, default 'none'; concert/concert_step = 'triad'):
  none  -- the bare two-voice statement.
  third -- one inner voice on the chord's THIRD (the colour); parallel-thirds with
           the bass, clean.
  triad -- two inner voices completing the chord (third + voice-led fifth), the
           contrary-motion realization with the soprano/bass parallel veto.
fill.py dispatches on the level (a data table of per-voice degree lines sharing one
veto realizer); forms_parse validates the value at the data seam; full_prelude
passes recipe.vordersatz_fill. voice_count stays 4 (the ceiling; third/none rest
the unused inner voices -- tolerated).

Verified: none -> {0,1}, third -> {0,1,2}, triad -> {0,1,2,3} (new falsifiable knob
test); default triad byte-unchanged from the pre-knob full-triad (C seed 43, 2
body-baseline errors). 132 prelude/fortspinnung tests green; forms test rejects a
bad fill level. Doc updated.

Outstanding (from the 16-combo cross-key verification, unchanged by the knob):
(1) a residual triad-fill veto gap in G major (across-rest D013 semantics) -- fill
clean in 14/16; (2) PRE-EXISTING outer-voice (0,1) parallels in the Vordersatz in
~7 keys (the broken-bass-vs-figure baseline, NOT the fill). Both to be findings;
operator to steer whether cross-key robustness is worth a full realizer / a bass
voice-leading fix. C (the audition key) is clean at every level. Branch s/vordersatz.

## 2026-07-09 (12:10) — Vordersatz full triad: two voice-led inner fill voices (2.5 -> full)

Operator: "add the fifth" (complete the Vordersatz triad). Built the second inner
fill voice, voice-led -- and hit the real counterpoint the fifth demands.

Path (checker = oracle throughout):
- A fixed fifth parallels the bass in perfect fifths (root C-F-G-C vs fifth
  G-C-D-G). Solved by realizing the two inner voices in CONTRARY motion (P
  descends 3-1-7-5, Q ascends 5-6-2-3): contrary so they never parallel each
  other, neither parallels the 1-4-5-1 bass by construction.
- The SOPRANO is free (the subject), so an inner voice can still parallel it (an
  octave an octave-shift can't fix). Added the walking-bass-style veto: each inner
  note is is_parallel_perfect_pair-checked against the soprano AND bass at the
  seam (sampled just BEFORE the fill's move, where the checker tests), and OMITTED
  if it would parallel -- the voice rests that chord (textbook incomplete chord).

Ripples the 4th voice forced (all resolved):
- brief_resolver_genre voice_count cap {2,3} -> {2,3,4} (imitative planners
  self-limit to {2,3}, so only bar-emergent genres reach 4).
- VOICE_VELOCITIES (68,58,50) -> (+50) for voice 3 (driver_outputs indexed it).
- fortspinnung.yaml voice_count 3 -> 4. harpsichord_scoring already handles 4.
- Voice-crossing WARNINGS (fills sit above the bass=voice1; index!=register order)
  -- cosmetic (one harpsichord body, hand identity moot to the clone-one render).

Verified (C, seed 43): the four statement chords sound C-E-G / F-C (IV drops its
3rd to dodge a soprano parallel) / G-B-D / C-E-G -- 3 full triads + 1 honest gap,
ZERO new [error] faults (the 2 body-baseline parallels unchanged). A cross-key
verification workflow (16 key/seed combos) is running to confirm the veto holds
broadly. Tests: fortspinnung + brief/driver/outputs/scorer green; model test now
{0,1,2,3}, fill test asserts chord-tones-only + confinement.

Docs: fortspinnung_operator.md 2.5-voice note updated to the full triad.

Rendered D:/Downloads/vordersatz_NEW_seed43_fulltriad.{flac,mid} (REAPER
harpsichord, Werckmeister/415, 4 voice tracks) -- a NEW filename beside the
third-only vordersatz_NEW_seed43.flac for A/B. Awaiting audition. Branch s/vordersatz.

## 2026-07-09 (11:21) — 2.5 voices: pseudo-3rd fill voice under the Vordersatz (third)

Operator ruling 2026-07-08: relax the 2-voice CAP (a debugging guardrail), allow
a "pseudo 3rd voice" -- "2.5 voices". Built the "third first" scope.

WALL first: a vertical struck triad is impossible in 2 voices -- a voice is
strictly monophonic (D008: note.end <= next.onset, no overlap, not even a block).
A 3rd simultaneous pitch IS a 3rd voice by definition. So the fill is a REAL voice.

Relaxation (principled): KEEP D008 (per-voice monophony -- it makes humanisation,
one-channel-per-voice, voice-leading checks work). RELAX the 2-voice ceiling.
No law caps voice count (checked laws.md); the cap was the genre voice_count.
harpsichord_scoring already supports voice_count==3 (extra voice on the right hand),
and range_guard requires every emitted voice be scored -- so voice_count 2->3.

Built: figuration/fortspinnung/fill.py -- vordersatz_fill() emits voice 2, each
NON-solo Vordersatz chord's diatonic THIRD sustained, seated at the octave nearest
the inner anchor (between bass and soprano centres). Wired into compose_full_prelude
(after render, on the shared step_spans clock). The third parallels the bass root
in parallel THIRDS (consonant) -> ZERO new voice-leading faults. The FIFTH would
parallel the bass in perfect fifths (a hard fault) -> deferred; it needs a voice-led
inner line (the walking-bass veto machinery), the next step if the operator wants
the full triad.

Verified (C, seed 43): voice 2 sounds E-A-B-E (the I-IV-V-I thirds) sustained, one
per statement chord; SILENT under the solo opening and through the spin -- 2.5
voices. 27 bars, errors unchanged body baseline (17/27), no new faults. 131
prelude/fortspinnung tests + 61 scorer/planner/exordium green. New falsifiable
guards: fill sounds pcs 4-9-11-4 and stays under the statement; model test now
asserts {0,1,2} with voice 2 confined to the opening. voice_count=3 with a resting
3rd voice through the spin composes/checks/scores clean.

Docs: genre voice_count 2->3 (commented); fortspinnung_operator.md gains a 2.5-voice
note (per-voice D008 intact, only the ceiling relaxed).

Re-rendered D:/Downloads/vordersatz_NEW_seed43.{flac,mid} -- REAPER harpsichord,
Werckmeister III / A4=415, 3 voice tracks. Awaiting audition. Branch s/vordersatz.

## 2026-07-08 (21:39) — Vordersatz: restore solo subject opening (operator ear-note)

Refinement of the prior Vordersatz entry after the operator auditioned
vordersatz_NEW_seed43: it "opens with both voices, soprano should state the
subject solo". The first cut forced solo_chords=0 (bass on the downbeat) -- an
over-correction of the professor's critique. Restored the invention/prelude
opening: the SOPRANO states the subject ALONE for _VORDERSATZ_SOLO_CHORDS (=1)
chords, THEN the bass ENTERS on the tonic and the I-IV-V-I foundation unfolds
root-in-the-bass. compile_vordersatz gained a `solo` param (prepends `solo`
soprano-alone tonic statements, asserts the engine opens on degree 1); the
journey still opens accompanied (its solo lives in the fore-statement now).

Verified (C, seed 43): chord 1 (I) is soprano-solo (C5-G4-E5...); the bass ENTERS
at beat 2.5 on C3 (tonic root) and walks C-F-G-C (I-IV-V-I) -- both the operator's
solo subject AND the professor's root foundation. 27 bars. 130 prelude/fortspinnung
tests green (selfsize 26->27; vordersatz guard rewritten: soprano opens alone,
bass enters on the tonic root -- falsifiable both ways). Errors unchanged body
baseline (bars 17/27); the fore-statement is parallel-clean.

Re-rendered D:/Downloads/vordersatz_NEW_seed43.{flac,mid} (plain harpsichord;
.wav retired per operator). Awaiting audition + commit approval. Branch
s/vordersatz, unmerged.

## 2026-07-08 (18:50) — Finding 0143: LilyPond shared-staff voice collision fixed; annotation marks left-aligned

Finding 0143 (medium, A002/A007) implemented on s/ly-crossstaff-voicexx.

WHAT: When a voice cross-migrates onto the other hand's staff (staff_excursion
commits, staff_assign moves the run), the two voices SHARE that staff. MusicXML
realised the shared-staff voice_number as <voice>; the LilyPond backend never
did -- it emitted \change Staff + explicit stems but no \voiceOne/\voiceTwo, so
LilyPond warned "needs a \voiceXx or \shiftXx setting" and the noteheads/stems
collided exactly where the hands share a staff. The two sinks disagreed from the
one (NotatedNote, LayoutTag) stream.

FIX: ly_staves.shared_voice_slots(notes, tags) projects the SAME voice_number
datum into per-note LilyPond slots (a (staff,bar) cell with >=2 voices is
shared; rank by voice_number -> \voiceOne/\voiceTwo). ly_voice threads the slot
and emits \voiceOne/\voiceTwo/\oneVoice inline after any \change Staff, resetting
the stem state so A2's explicit \stemUp/\stemDown re-asserts (backend still never
re-decides a stem). The old staff_block "two native voices" \voiceOne injection
was removed -- it never fired for a migrated visitor and duplicated the new path
(A007). lilypond_writer computes the slots once (grand staff only).

ALSO (operator 2026-07-08): annotation rehearsal marks are now LEFT-aligned --
layout_block(mark_left=True) emits \override RehearsalMark.self-alignment-X=#LEFT
only when an annotation is engraved; the clean urtext omits it. LAYOUT_BLOCK
became the function ly_score_frame.layout_block(*, mark_left=False).

BOB (perceptual): The shared-staff bars now read as two clean independent lines
-- the migrated left hand sits in the treble as a proper second voice with its
columns offset, and the vacated bass staff shows its rests, instead of the
former smear of overlapping noteheads. The rehearsal marks (IAC, Mod Am, Mod G)
now start at the barline and read rightward, so each label clearly belongs to the
bar it opens rather than floating centred over the line. Nothing about the sound
changed -- the .note/.mid are byte-identical; this is purely how the page reads.

CHAZ (architectural): One numbering, two sinks -- the A002/A007 defect is closed
by making both backends consume staff_assign.voice_number, not by teaching the
LilyPond backend a private rule. shared_voice_slots is a pure projection of the
tag stream (like vacant_bars), so it stays deterministic (A005/A008) and unit-
testable without LilyPond. Collapsing the native-cohabitation and cross-migration
cases onto the single per-note mechanism removes the forked staff_block branch
(A007). The stem-state reset is the one subtlety: a \voiceXx re-defaults the stem,
so the explicit-stem state machine must re-assert -- handled in _prelude_tokens,
covered by the existing stem fixtures staying green.

VERIFICATION: invention C seed 13 (the repro) -> 6 \voiceOne/\voiceTwo (was 0),
LilyPond 2.24.4 compiles clean AND annotated .ly with ZERO voiceXx/shiftXx
warnings; PNG audition confirms no notehead collision and left-aligned marks.
New falsifiable tests: notation_layout_test.CheckSharedVoiceSlots,
notation_ly_beams_test.CheckSharedStaffVoices +
CheckCompile.check_shared_staff_compiles_without_voicexx_warning,
annotation_engrave_test.check_marks_are_left_aligned. 261 notation/annotation/
output tests pass; lawcheck clean on all touched src; validate.py OK (136).
Docs: notation_output.md S6.3, annotation.md S7.

STATUS: awaiting operator approval to commit (ruling 2026-07-03). Not merged.
## 2026-07-08 (17:58) — Vordersatz fore-statement + Kopfmotiv-length knob (fortspinnung bass fix)

Music-professor critique of publish/001_Fortspinnung: the bass was wrong -- the
opening never STATED the tonic (bar 1 had one bass note, on the last 16th; the
descending-fifths wheel churned from note 1, wandering to F# by bar 2). Diagnosis:
the fortspinnung tower is all Fortspinnung, no Vordersatz -- compile_prelude opens
already-spinning, and the bass renderer faithfully arpeggiates that wandering
skeleton. The bass isn't independently wrong; the skeleton it serves has no
fore-statement.

Fix (two form-data knobs, A003):
- vordersatz engine (engines.yaml): cadential (spinning:false) I-IV-V-I, every
  step root-pinned -- the textbook Vordersatz frame. compile_vordersatz (plan.py)
  emits it as PlanSteps in the home key, STATIC, bass PRESENT from the downbeat
  (solo forced to 0 -- the fore-statement replaces the bassless flourish), the
  Kopfmotiv riding it; full_prelude PREPENDS it ahead of the spun journey so the
  arch/climax/lock indices span the whole piece. Bass intensity "broken" -- the
  root is arpeggiated, not held, so the operator's bass-arpeggio/lead identity
  survives. concert/concert_step turn it on.
- kopfmotiv_notes (PreludeForm field, default 5 = shipped forms byte-untouched):
  concert/concert_step -> 6 (a squarer, more legible fore-statement head; also the
  base harmonic rhythm, since each chord spans one figure).

Verified from the .note (C, seeds 42 concert / 43 concert_step): bar 1 beat 1 now
sounds C3 (the tonic ROOT) in the bass, arpeggiating I(C)-IV(F)-V(G)-I(C) with the
root on each strong beat, then the wheel spins out of it at ~bar 2.5. 26/27 bars
(self-sizing absorbed the +1.5-bar statement and the longer head).

Tests: 130 prelude/fortspinnung tests green. New falsifiable guards --
fortspinnung_vordersatz_test (tonic root planted on the downbeat; a no-vordersatz
form opens bassless), forms_test (kopfmotiv_notes/vordersatz parse + reject a
sub-2 head, a non-int head, an undefined engine, a SPINNING vordersatz engine);
selfsize_test length 21->26 updated. Vordersatz opening is parallel-clean; the
1-2 parallel_perfect errors are all in the body (bars 17/22/26), the pre-existing
baseline. Spacing warnings up (low arpeggiated bass under high treble > 30-st
ceiling) -- D012-tier, ear-judged.

EAR-GATE (operator judges): plain-harpsichord A/B rendered to D:/Downloads --
vordersatz_OLD_published.wav (the critiqued version) vs vordersatz_NEW_seed43.wav
(fixed). NOT the full Werckmeister/415 condition (FluidSynth retired today; the
REAPER/ensemble render path is not wired here). Awaiting audition + commit approval.
Branch s/vordersatz, not merged.