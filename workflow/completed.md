# Completed

## 2026-07-06 (21:45) — Genre files drop .genre. infix; byte-identity guard removed

Two changes on s/genre-rename (external worktree).

1. Genre filename rename. `data/genres/*.genre.yaml` -> `data/genres/*.yaml`
   (25 files, git mv). Updated the load-bearing lookups: `vector_resolver`
   `_load_preset`, `brief_resolver_genre._load_and_overlay`, and lab_core's
   two path builders + the `meta()` glob/removesuffix + the `_template_id`
   regex/replacement. Kept the lab manifest `file:` template, the MANUAL.md
   knob anchor, and the regex mutually consistent (proven by
   lab_manual_help_test, 10 passed). Fixed 3 test temp-fixtures + yaml_editor
   path strings. Swept current-state docs + code comments (55 filename refs,
   byte-level replace preserving CRLF); archives/completed.md left verbatim.
   Targeted tests: brief_resolver + vector_resolver + figuration + lab_core +
   yaml_editor = 89 passed; lab_manual_help = 10 passed.

2. Byte-identity guard removed permanently (operator ruling 2026-07-06: "there
   are no byte-identity checks, remove them permanently"). Deleted
   tests/byte_identity_guard_test.py + tests/golden/byte_identity/ (5 .note
   goldens + .gitattributes), and the embedded byte-identity check +
   _GOLDEN/_Path in melody_core_test.py. Cleaned 4 live code/test docstrings
   that named the deleted file; broad "byte-identity" concept prose in design
   docs + code comments left intact (documents determinism reasoning, A005 is
   a separate live law). No hook/runner/import hard-depended on it (pytest
   auto-discovery). melody_core (17) + archetype_steer/figuration_trading (18)
   green after excision.

Zero musical change (pure rename + test removal); no audition needed. NOT yet
committed (awaiting operator go-ahead; --no-verify pre-authorised).

## 2026-07-06 (20:25) — Genre taxonomy: Phases 2-5 completed (figure families, sectional, assembly, ground)

Second push on s/genre-taxonomy: built the deferred remainder so all five phases
are implemented, not just scaffolded.

- Phase 2 COMPLETE: built the two unbuilt figure families -- walking_bass
  (figuration_walk.py, a stepwise walking bass under a held chord third, the bass
  is the feature) and scalar (figuration_scalar.py, a diatonic scale-run passaggi
  over a held bass) -- plus chordal (figuration_chordal.py, block root+third, the
  sectional-contrast texture). render_figuration now dispatches via a declarative
  _FIGURE_FAMILIES map (A001). Closed the silent-fallback gap: a legal-but-unbuilt
  figuration idiom (pedal/dialogue/suspension_chain/batterie) now THROWS instead of
  rendering as arpeggio. All four figure idioms fingerprinted with cross-idiom
  rejection (walking_bass reads the bass voice, others the lead). Fault-clean across
  the key/seed sweep.
- Phase 4 COMPLETE: SectionalModel (composition_model/sectional.py), the 5th Form,
  registered in MODELS. Reuses the figuration spine + span-splitter and assigns each
  section its OWN figure family from a two-texture palette (running idiom vs a
  chordal/scalar contrast), so sections block-contrast and return (R-C-R-C). Per-
  section idiom carried on the new FigurationSpec.figure_family (default None =
  whole-piece, byte-safe). Occasions toccata/fantasia/overture/rondeau compose
  fault-clean with genuine section alternation; toccata_C_42 added to the byte guard.
- Phase 5 COMPLETE: assembly/suite_composer.py compose_suite() -- above the Form
  axis, no model surgery. Sequences a data-driven movement list (data/taxonomy/
  suites.yaml) through compose() with key unity + per-movement seed. suite and
  partita ship (4 movements each), all fault-clean. compose.py routes --occasion
  suite/partita to it.
- Phase 3 more: per-genre variation ground (ResolvedBrief.ground_degrees, read from
  the genre `ground:` field). Passacaglia now has a DISTINCT recurring bass ground
  (1-4-7-5, i-iv-VII-V, 25/25 clean) vs the chaconne's harmonic ground -- byte-safe
  (chaconne/folia unchanged). Added aria (song, periodic 4/4). The iconic descending
  lament tetrachord (1-7-6-5) stresses the renderer seam (20% faulty) -> finding 0139.

Findings 0135/0137/0138 flipped to IMPLEMENTED with resolutions; 0136 updated (aria
ships; unusual metres blocked on cadence templates); 0139 filed (descending-ground
seam); 0133 (fugue/full housekeeping) + 0134 (dance overlay) remain open. Docs
updated (composition_model_registry: 5 Forms + assembly; genre_taxonomy status: all
5 phases built).

VERIFICATION: 198 passed / 1 skipped broad sweep (adds sectional/assembly/ground/
fingerprint tests); byte guard green (5 genres incl toccata); lawcheck clean on the
new src (assembly __init__ emptied per L018); validate.py 133 findings valid.

BOB (perceptual): The four figuration idioms now read as what they name -- the
walking bass strides in even steps under a sustained third; the scalar passaggi runs
the scale; the chromatic leans its semitones; the arpeggio breaks the chord. The
toccata genuinely alternates a running scalar passage against struck chordal blocks
and returns -- a real sectional shape, not one texture throughout. The passacaglia's
i-iv-VII-V bass tread is distinct from the chaconne's returning ground. The suite is
four contrasting movements in one key. All clean; none of it auditioned by the
operator yet (idiom textures and the new Forms are ear-gated for taste, not
correctness).

CHAZ (architectural): Every new texture is a self-contained span renderer on the
shared frame (_bar_base_positions / _line_roles), dispatched by one declarative map
-- adding a figure family is one entry + one renderer. The sectional Form is pure
reuse: it borrows the figuration spine and span-splitter and only overrides the
per-section family assignment; per-section idiom rides an optional FigurationSpec
field, so every other span is byte-identical. The assembly is orchestration, not a
model -- it sits above compose() and touches no Form. The variation ground became
data (a brief/YAML field) with a byte-safe default, so a new ground is a YAML. The
one honest boundary: the descending-lament ground exceeds the renderer's current
seam-parallel avoidance, tracked (0139) rather than papered over.

## 2026-07-06 (19:41) — Genre taxonomy: Occasion/Form/Idiom vectors (Phases 0-3)

Implemented docs/Tier3_Design/genre_taxonomy.md on s/genre-taxonomy. The three
vectors (Occasion x Form x Idiom) are now first-class; genre is shorthand for a
triple.

BUILT & VERIFIED
- Phase 0 -- vector scaffolding. data/taxonomy/legality.yaml (the matrix, data
  A003); src/brief/vector_resolver.py (infer Form from occasion default, seed-draw
  Idiom, throw on illegal cells with the matrix in the message);
  --occasion/--form/--idiom on tools/compose.py (--genre is a preset for a triple);
  hard field migration composition_model: -> form: across all 7 genre files (+
  lab_core, brief_resolver, the resolver now rejects the stale key). Falsifiable
  validators: tests/vector_resolver_test.py rejects (fugue,figuration),
  (minuet,variation), an unknown idiom, an idiom illegal for its form.
- Phase 1 -- fortspinnung retired from the MODELS registry into an IDIOM on the
  figuration Form (honours genre_pluralism.md S6). FigurationModel delegates its
  divergent seams (journey/length/spine/sections/render) to the tower when
  idiom==fortspinnung; form: fortspinnung is now an error. Byte-identical: proved
  mine==master for prelude+fortspinnung, added the fortspinnung_C_42 byte guard.
- Phase 2 -- idioms selectable AND effective on figuration: broken_chord->arpeggio
  (default, byte-identical), chromatic->chromatic (genuinely different output),
  fortspinnung->tower. The originating broken-chords-via-compose.py bug is closed.
  Falsifiable idiom-fingerprint validator (idiom_fingerprint.py + test: each render
  rejected by the OTHER idiom's checker). walking_bass/scalar are legal but their
  figure families are unbuilt -> a hard, named error, no silent fallback.
- Phase 3 (partial) -- 13 new occasions ship as presets over the built Forms, all
  compose fault-clean: dances allemande/courante/sarabande/gavotte/bourree/rigaudon
  (periodic); fughetta/ricercar/capriccio/canzona (imitative); folia/passacaglia/
  partite (variation). formal_planner falls back to Form-default lengths, so adding
  an occasion is now a YAML -- no planner edit. Also fixed a latent bug the
  allemande surfaced: the Zaertlichkeit affect declared contour: wave (invalid);
  fixed to mixed at source.

DEFERRED (findings 0133-0138): fugue_2->fugue rename + evict full (housekeeping);
dance overlay (accents/upbeats); walking_bass/scalar figure families; canon
strict-imitation invariant + gigue/compound-metre dances; Phase 4 sectional Form
(toccata/fantasia/overture/rondeau/aria); Phase 5 assembly (suite/partita).

VERIFICATION: byte-identity guard green (minuet/chaconne/prelude/fortspinnung; the
prelude golden was PRE-EXISTING stale on master -- proved via git stash -- and
regenerated to master's true output). 210 passed / 1 skipped across the broad
targeted sweep (brief/vector/compose/figuration/fingerprint/composition_model/
fortspinnung/driver/formal_planner/gait/lab/scorer). validate.py: findings valid.

BOB (perceptual): The chromatic prelude threads chromatic lower-neighbours between
chord tones (F#->G, the semitone lean into the fifth) -- an audibly chromatic
figuration, distinct from the arpeggio prelude's clean triad-outlining, and it is
what the idiom name says. Faultless. The sarabande is a clean singable slow-triple
periodic gait, but does NOT yet carry the sarabande's identity (the weighted second
beat): perceptually it is a slow periodic piece, not yet a sarabande -- exactly the
gap the deferred dance overlay (finding 0134) fills. No existing genre changed a
note (byte-identical), so nothing previously auditioned was disturbed.

CHAZ (architectural): The idiom selects the figure family through one data map
(IDIOM_FIGURE_FAMILY) resolved once in the brief layer; the renderer is untouched.
Clean two-layer separation -- legality (data) says an idiom is valid for a form;
the build-gate (code) says whether its figure family exists -- no if-chain. The
fortspinnung retirement is delegation, not a fork: FigurationModel holds the tower
as an idiom delegate, the registry shrank by one, byte-identity proves the re-homing
moved no notes. New occasions cost one YAML each because the formal_planner
per-genre-length coupling is severed (form-default fallback). Standing debt: the
two figuration planners (tower vs figure engine) still co-exist -- tracked (plan
S7), not converged; the dance occasions are structurally present but idiomatically
thin until the overlay lands.

## 2026-07-06 (18:19) — Genre taxonomy plan: occasion/form/idiom vectors

ï»¿Wrote docs/Tier3_Design/genre_taxonomy.md: the Occasion x Form x Idiom
implementation plan. Promotes occasion/form/idiom to first-class CLI vectors;
genre becomes shorthand for a triple. Retires the fortspinnung composition_model
into a figuration idiom (honours genre_pluralism.md section 6). Includes the
exhaustive occasion/form/idiom matrix with built/partial/not-built status, a
6-phase build plan (broken-chords-via-compose lands at Phase 2), and the
Idiom-terminology reconciliation (Idiom = surface manner; national style demoted
to a parameter). Four operator decisions ruled 2026-07-06 (hard-migrate genre
YAML, ratify idiom vocabulary, --form inferable, assembly in scope). No code
change.

## 2026-07-06 (17:06) — Rename compose_cli.py -> compose.py; --home-key minor='m' + allow flats

Operator 2026-07-06: (1) rename tools/compose_cli.py -> tools/compose.py;
(2) make the minor-key syntax obvious in the prompt feedback; (3) "allow Eb here"
(accept flats).

Changes:
- git mv tools/compose_cli.py -> tools/compose.py (+ tests/compose_cli_test.py ->
  tests/compose_test.py, import updated, logger renamed "compose_cli"->"compose").
  Live refs swept (README, examples/README, index.md, docs/Tier4+5, phasea/b/b2,
  todo.md, publisher/_paths, solve_pool, base.py + fortspinnung_model comments,
  driver_test docstring). Archives + completed.md history left as the record.
- --home-key help + docstring now make MINOR obvious: MAJOR = bare note
  (C, Eb, F#), MINOR = append 'm' (Am, Ebm, F#m). New _assert_home_key validates
  the flag at entry against theory.harmony_scale.KEY_PC (sharps AND flats) with a
  message that names the 'm'=minor rule -- catches the silent-bad-key footgun
  (a bad key used to compose a wrong piece silently).
- "allow Eb": KEY_PC already carries flats, so the CLI accepts them. But
  fortspinnung's key_from_name had a PRIVATE sharp-only _PC_OF_NAME that threw
  "use sharp notation" on flats. Switched it to reuse parse_key/KEY_PC (A007: no
  duplicate note table) so Eb/Ebm actually compose in fortspinnung. Pitch-class
  based, so Eb engraves as D# -- audibly Eb (operator judges by ear).

Verified:
- tests/compose_test.py 12/12 (incl. flats accepted, garbage rejected); broad
  batch 97 passed, 1 PRE-EXISTING unrelated red (driver_test sidecar velocity).
- fortspinnung: Ebm now composes (was rejected); Eb major 21 bars 0 errors;
  sharp C/42 .note BYTE-IDENTICAL to golden (sharps unaffected).
- --home-key H fails loud with the obvious rule message.
- Found separately: prelude+minor fails ("figuration bass stalled") -- a
  pre-existing engine limit, not this change.

PENDING: runtests.cmd + lawcheck (flagged). Awaiting operator commit approval.

## 2026-07-06 (16:50) — fortspinnung self-sizes: model ignores total_bars, other genres use it

Operator ruling 2026-07-06: "fortspinnung naturally has N bars, it ignores
total_bars. other genres will use total_bars." (Dropped the earlier grow-to-
target idea as over-engineering.)

Root cause the generic path exposed: when total_bars is None, formal_planner
SEED-DRAWS from GENRE_BARS_RANGE -- fortspinnung's (30,40) drew 32, so the
inline compose_cli / publisher framed 32 bars (11 empty trailing) around a
21-bar tour. The canonical entry (compose_fortspinnung) dodged this by pre-
computing 21 and passing it explicitly -- a caller-side patch, not a fix.

Fix -- the model decides its own length (registry dispatch, A001, no branch):
- CompositionModel.resolve_total_bars(brief, requested) -> int|None, DEFAULT
  IDENTITY (base.py): every bar-planned genre honours the request (explicit, or
  None -> planner seed-draws) unchanged.
- FortspinnungModel overrides it to return emergent_total_bars(brief) (the spun
  tour's own bar count), IGNORING requested.
- emergent_total_bars() added to fortspinnung_plan.py -- the ONE source (was
  duplicated in fortspinnung_compose.fortspinnung_total_bars, now deleted).
- driver.compose calls total_bars = model.resolve_total_bars(...) once, before
  planning, so EVERY entry point (compose_cli, publisher, compose_fortspinnung)
  gets the tour's true length.
- compose_fortspinnung no longer precomputes/passes total_bars (dead code gone).
- Doc drift fixed in lockstep: fortspinnung_model/plan/compose docstrings,
  formal_planner fortspinnung comment, compose_cli --bars help + inline example.

Verification (pipeline, C/seed 42):
- Fortspinnung now 21 bars from ALL entry points: inline no --total-bars (was
  32!), inline --total-bars 32 (ignored), audition, publish -- all 21, and .note
  + score .mid BYTE-IDENTICAL to the pre-change audition golden.
- Bar-planned unaffected: prelude --total-bars 16 -> 16; no --bars -> seed-draw 32.
- Publish self-sizes with NO --total-bars -> 002_Fortspinnung_C_Major, 21 bars,
  full bundle incl .brief.
- Tests: tests/fortspinnung_selfsize_test.py (3) + compose_cli_test (8) green;
  seam_contract/driver/formal_planner/fortspinnung_*/prelude_* batch 73 passed,
  1 PRE-EXISTING unrelated red (driver_test check_sidecar_replay_zero_intensity_
  is_mechanical: humanisation velocity 74 vs 84 -- fails identically on unmodified
  main; not touched by this change).

Bob: composed music byte-identical to the ear-approved fortspinnung_C_42; no new
perceptual surface. Chaz: length is now a clean pre-plan model seam; the caller-
side precompute duplication is gone. PENDING: runtests.cmd + lawcheck (flagged).

## 2026-07-06 (16:27) — compose_cli: inline --genre brief + total_bars (fixes --publish/.brief for fortspinnung)

Operator hit: `fortspinnung_audition.py --publish` is refused (that tool never
had --publish) and so no .brief. Redirected to the canonical generic path:
drive compose_cli.py directly with genre/seed/home_key/total_bars + --publish.

Change (tools/compose_cli.py, +60/-8; tests/compose_cli_test.py new):
- positional brief YAML is now OPTIONAL (nargs="?"); compose inline from
  --genre (+ optional --home-key/--home, --seed, --total-bars/--bars).
- new _brief_dict_from_args: EITHER a YAML file OR an inline --genre triple,
  exactly one source; both/neither/missing-file/non-mapping-YAML all fail loud
  (defensive against faulty external data). Seed stays owned by the per-seed loop.
- --bars gains the --total-bars alias; --home-key gains --home.
- No genre special-casing (A001): the CLI stays generic; the operator owns
  total_bars, and a too-short value trips the model's own assert (fail-loud, no
  silent orphaned tail).

Verification (pipeline run, seed 42, C):
- 8/8 targeted tests green (tests/compose_cli_test.py).
- Inline `--genre fortspinnung --home-key C --seed 42 --total-bars 21` produces a
  .note AND score .mid BYTE-IDENTICAL to the canonical fortspinnung_audition
  render. Correctness bar met: the inline invocation composes the same piece.
- `--publish` now accepted and runs end-to-end: bundle
  publish/001_Fortspinnung_C_Major/ with .brief (the missing file), FLAC
  (Werckmeister-III/415, 0.35, Zell), PDF, MusicXML, .note/.mid/.human.mid,
  .humanise.json, .trace. 0 hard faults.

Note (not filed): fortspinnung with total_bars OMITTED over-sizes to 32 bars
(11 empty trailing bars) instead of the tour's 21 -- the generic planner default,
harmless-but-wrong. fortspinnung's canonical entries always pass total_bars; the
--bars help now flags it as required for emergent-length genres.

PENDING: runtests.cmd + lawcheck (flagged, not run per operator standing rule).
Bob/Chaz: composed surface byte-identical to the prior-auditioned fortspinnung_C_42,
so no new perceptual surface; the change is entry-point only.

## 2026-07-06 (15:54) — Prelude counterpoint pass: seed 42 formally passes (0 hard faults)

**Session outcome.** Branch s/prelude-plan-cont. The concert prelude seed 42
(the ear-approved anchor) now composes with ZERO hard faults -- it formally
passes the acceptance checker. Operator ear-approved 2026-07-06.

**#0122/#0131 counterpoint pass (the milestone).**
- The parallel octaves on seed 42 (7) were ALL the `ornament` accompaniment
  engine shadowing the lead: its mordent had no D013 veto and its entry leapt to
  the chord root in parallel with the figure. New `bass_ornament.py` gives the
  ornament two composed, deterministic vetoes (no displacement, no humaniser --
  the operator's #0131 direction): the ENTRY voice-leads to the chord tone that
  clears the cross-boundary parallel (a momentary inversion; the boxed concert
  bass register has no clear root octave), and a paralleling MORDENT holds the
  main note instead. Boundary pitches threaded render_prelude -> render_chord ->
  _static_chord -> render_accompaniment. seed 42/44 parallels 7 -> 0.
- The 3 section_boundary hard faults were false edges: the fortspinnung section
  grid tiled one placement-only FigurationSpec per bar-quantised KEY RUN, but the
  tower's chords sit on a 5/16 grid, so a sustained bass crossed a tile edge and
  R016 fired. Collapsed to a SINGLE section spanning the piece (accurate: the
  tower is one continuous prelude, one PAC, no interior boundaries). seed 42
  section_boundary 3 -> 0.
- seed 43 keeps 1 residual parallel -- a carrier-swap DIALOGUE seam parallel (a
  different subsystem, render_answer, whose veto resets across the swap). Within
  the dialogue's own <=3 design tolerance; operator ruled LEAVE it 2026-07-06.

**Byte-pin softened (operator ruling).** Retired tests/golden/fortspinnung/
s1_low.mid and the byte-for-byte reproduction guard; replaced with musical
invariants (two voices, perpetual-motion 16th lead, no crossing, <=3 parallels).
The rigid byte-pin was the byte-identity pattern the operator retired; it would
have blocked intended musical improvements instead of catching real regressions.

**Warning-display (operator principle: a fault we act on, or we don't show).**
piece_checker logged EVERY fault at INFO, but WARNINGS never gate or score (only
errors do, driver_pipeline._gate_and_score). 84 spacing warnings per concert
piece (all flagging fix A's intended widening) buried the real hard faults. The
checker now logs only actionable ERROR faults at INFO; warnings drop to DEBUG,
still traced. No detection/gating change.

**#0130 deferred (severity low).** Re-measured: 0/288 renders overshoot the
harpsichord compass -- the rise 9->6 + bands already closed it, and the checker
backstops. A sound gate-level guard needs the plan-first / per-candidate render
the inventions will build; deferred there.

**Bob (perceptual).** Operator ear-approved seed 42. No independent Bob read
(operator judges by ear).

**Chaz (architectural).** The counterpoint faults traced to two rigid seams: a
per-chord accompaniment engine blind across chord boundaries, and a bar-quantised
section grid imposed on a 5/16 tower. The ornament fix threads the boundary
vertical so the engine voice-leads at source (no post-hoc repair); the section
fix removes a false abstraction (per-key tiles) the tower never had. bass_engines
split its ornament logic to bass_ornament (M008).

**Also this session (committed separately / discarded):** task1 PeriodThreads
bundles landed earlier (@a711ed4). A FLAC-output tooling change was built then
DISCARDED at operator request (the lab tool files carry pre-existing lawcheck
violations the pre-commit hook rejects; not worth fighting here).

**Pending (unchanged):** runtests.cmd (full) + corpus byte-identity guard still
not run. Committed per operator; NOT merged to master, NOT pruned.

## 2026-07-06 (14:02) — Publisher built: --publish bundles, Werckmeister/415 FLAC, LilyPond PDF

Built a **publisher** for the engine (operator request). New top-level
`publisher/` package + a `--publish` flag on `compose.py` (tools/compose_cli.py).
Each `--publish` emits `publish/NNN_Title_Key_Mode/` (monotonic index) holding
the full generator output (`.note/.mid/.human.mid/.humanise.json/.trace`), the
resolved `.brief` (net-new ResolvedBrief -> YAML dumper), a Werckmeister-III /
A4=415 `.flac` render (0.35 humanisation, Zell harpsichord), the engraved
`.musicxml`, and a LilyPond `.pdf` (composer "SÃ©renda" + Roman-month date; the
`.ly` is compiled but not kept).

Decisions (operator-approved this session): (a) `publisher/` is a NEW package
that IMPORTS the engine -- nothing relocated (the render/notation/compose code
IS the engine; moving it would break every import + the byte-guard). (b) FLAC
instead of MP3 -- fluidsynth emits FLAC natively (lossless, no new dependency);
there is no ffmpeg/lame on the box and fluidsynth's libsndfile cannot do mp3.
The requested `.mp3` is therefore `.flac`.

Tuning built from scratch (memory's `tuned_render.py` does not exist in-tree):
parse `werck3.scl` -> per-key FluidSynth `tune` cents with A4=415 baked in,
issued via a `-f` command file during fast-render; sub-audible MIDI 0-1 clamp to
>=0 (fluidsynth rejects negative pitch). FFT-verified on isolated tones: A4
415.00, A3 207.5 (-1c), C4 248.44 (Werckmeister's non-equal value, -0.05c), E4
311.25 (-2.6c) -- the temperament genuinely reaches the audio, not just A=415.

Engine seams (3 files, all backward-compatible optional params, corpus path
byte-identical): `ComposeResult` now surfaces `brief/scoring/tempo`;
`engrave_score`/`build_score_source` accept `composer`/`composed_on` (None keeps
the "AMC yy/mm/dd" default -- 71 notation/brief/render tests green).

--- BOB (perceptual) ---
The music is the engine's existing output, untouched -- the prelude is the
familiar running-16ths-over-walking-bass figuration (BWV 846 idiom), the minuet
its periodic dance, the chaconne its ground. What is NEW to the ear is the
listening CONDITION: Werckmeister III at A4=415 on the Zell harpsichord. That
temperament is historically apt for this repertoire -- the near-pure thirds in
the home keys (C-E at 390c, not equal's 400c) should give the tonic regions a
sweeter, more "settled" colour than equal temperament, with the remoter keys
tenser. Whether that colour is *right* for each piece is a taste call only the
operator can make on audition; I can only certify the tuning is correct and the
render clean. Fault counts are the engine's own, unchanged (prelude 5 R015
warnings, minuet 0, chaconne 3) -- no new musical regression, because
composition did not change.

--- CHAZ (architectural) ---
Clean edge/core split: the publisher is pure infrastructure (A006/A008) that
composes through `driver.compose` and does every render/encode/engrave/write at
the edge; the engine never imports it. The only core changes are three additive
optional-parameter seams, so the domain stays independent and the corpus surface
is byte-identical. Determinism boundary respected: the publish date and the
tuning both sit PAST the engraving boundary (A005 does not reach them), so the
`.note`/`.mid` stay reproducible while the `.pdf`/`.flac` may legitimately carry
the day's date. Modules are small and single-purpose (scala/tuning/render/
score_pdf/brief_dump/naming/publish), lawcheck-clean (L001/L016/L018/L019/M008).
One structural note: the publisher reads FluidSynth via the same
`SERENDA_FLUIDSYNTH_DIR` env contract the lab uses rather than importing
lab_core -- a deliberate decoupling (two peer edge tools, one env knob), not a
duplicated constant. The resolved-brief dumper is the canonical fill of a real
gap (ResolvedBrief had no serializer anywhere).

Status: on `s/publisher`, NOT committed (awaiting operator approval per 2026-07-03
ruling). Pre-existing `tools/compose_cli.py` L001/L016 (batch try/except +
dashboard print) left untouched -- not mine, load-bearing. `publish/` gitignored
(large FLAC/PDF binaries, like `/output/`); fluidsynth junction created in the
worktree (remove link-only before any prune).

## 2026-07-06 (12:21) — 1a.2 PeriodThreads per-concern bundles (byte-identical) + #0129 closed

**Task.** Plan item 1a.2 (prelude_refactor_plan.md): split the flat
`PeriodThreads` per-period scratch into per-concern bundles so thread-ownership
is part of the rider/bass-engine contract. Branch s/prelude-plan-cont.

**What changed.** New `src/figuration/fortspinnung/period_threads.py` holds five
bundles -- `DialogueThread` (foll/lead/high), `LeadThread` (the figure seat),
`LowThread` (the low seat), `PedalThread` (octave/octave_since/prev_bass_pc),
`WalkThread` (prev_walk) -- each owning its own reset. The two-file hardcoded
`boundary_reset` is gone: `PeriodThreads.texture_boundary()` (a static<->dialogue
seam clears the dialogue answer only) and `carrier_swap()` (a swap restarts the
answer + the lead seat) now own the keep/clear partition. `period.py` and
`prelude.py` updated to the bundle field paths + `PeriodThreads.fresh(base)`.
The plan section-5 sketch named 4 bundles; the 5th (LeadThread) is a real concern it glossed.

**Byte-identity.** The partition is preserved EXACTLY. Oracles green: the
`s1_low.mid` golden (full render byte-compare), `fortspinnung_model` composed-
pitch pins, and every `voiced=False` pin. Two new falsifiable tests in
`prelude_texture_test` pin the boundary and swap partitions (each names the
fixture it must reject). Full fortspinnung+prelude group: 112 passed, 1 skipped.
Lawcheck-clean: period_threads.py 33 stmts (L022-exempt/ASCII/no-try), period.py
63->53, prelude.py 45->43.

**Also closed #0129** (evolved span test stale after cadential_close): the run
surfaced the pre-existing failure the finding documents; replaced the CLOSE_
DURATION-pinned assertion with `end == max(onset+duration)` over the rendered
events (robust to the bundled ta-da-DAAH close length) + the 1/16-grid invariant.

**Correction to the task premise.** task1 was framed as blocked on the period.py
M008 split (#0127); that split already landed (@2691048, ancestor of this
branch), so #0127 is implemented and the blocker was gone. 1a.2 also unblocks the
*canonical* fuller fix A (task3): `bass_drop` can now thread through
`render_chord` (period.py at 53/80) instead of the executor-level sidestep, and
a structural-bass walk's cross-chord memory has a bundle home.

**Bob (perceptual).** No perceptual change by construction -- the refactor is
byte-identical, so nothing to audition. The last ear-approved render is unmoved.

**Chaz (architectural).** The per-chord scratch was a flat bag whose reset
taxonomy was smeared across two files (period.render_chord's swap-reset +
prelude.boundary_reset), so a new accompaniment engine's memory had no field and
no keep/clear entry -- the exact wall section 5 flagged. Bundling by concern with each
owning its seam policy turns reset-ownership into a one-place contract; adding a
bass engine that must survive a texture boundary is now a bundle + a line in
`texture_boundary()`, not a cross-file edit. period.py shed the 9-field dataclass
and dropped under cap. Clean.

**Pending (unchanged, operator-gated):** runtests.cmd (full) + corpus
byte-identity guard; commit awaits operator approval (no commit/prune ruling).

## 2026-07-06 (11:34) — Calm verdict landed: density band + touch profile + tempo 96; shipped render delivered

ï»¿Operator verdict on the calm-head diagnostic: "excellent, best we've done so far."
Landed the whole calm arc canonically (all data/gate-level, engine re-composes):

- head_distinct_band [5, 9] on concert/concert_step (forms.yaml; parsed by the shared
  _parse_band; PreludeForm field): per-key distinct >= lo REPLACES the global distinct
  floor for banded forms (passes_gate gains a distinct_floor param; global floor 10 and
  every unbanded form byte-unchanged); the busiest key <= hi. Selects the calm family
  (the winner's cluster, distinct 8; real 846 bar 1 = 5; the old floor forced 2x the
  reference's busy-ness = the residual harshness). Side effect: restores the seed pool
  (~22 heads) the top band alone had left at ONE for concert_step.
- Touch profile landed (data/humanisation/instruments/harpsichord.yaml): velocity
  window 38-102 -> 62-74 (mid-anchored whisper; the old wide window was calibrated to
  the old player and read as striking force = elbows on Zell), gates 0.88/0.85 ->
  0.98/0.98 (runs bind; phrase-end breath 0.90; staccato kept). SHARED PROFILE: other
  genres flagged in-file for re-listen under the standing condition.
- Genre tempo 112 -> 96 (every approved render of the arc is at 96; the 112 ruling
  predates the listening condition).
- Verification: prelude/fortspinnung/tuning battery 124 passed / 1 skipped / 1 failed
  (= the pre-existing 0129 evolved-span failure, on master); two stale test
  expectations updated (WalkMetrics.top field; the step-leg gate test now asserts at
  the form's own density calibration). Lawcheck clean. Shipped render verified:
  velocities exactly 62-74, no range faults, no spacing faults; remaining = #0122
  parallels + R016 boundary truncations.
- Rendered the TRUE shipped output (genre defaults, seed 43 C, humanised, chain):
  D:/Downloads/fortspinnung_C_43.human.werck3-a415.wav.

The branch is complete and coherent; asking the operator for commit/merge approval.
runtests.cmd PENDING (flagged, not run, per standing workflow).

## 2026-07-05 (23:51) — Stagger rejected (0131 redirected); gate rejects real Bach (distinct floor 2x); calm-head diagnostic rendered

ï»¿Operator verdicts: register fix = "better but still a little harsh"; the +1/32 stagger
preview = "plinky, harsher" -- DISPLACEMENT REJECTED (it doubled the attack MOMENTS).
Finding 0131 fix-direction revised in place: Bach's device is FEWER accompaniment
attacks (staggered held-voice entries, the run alone), never shifted ones.

Residual-harshness measurements vs the BWV 846 reference:
- per-bar ambitus (all voices): ours median 38 semitones, 846 median 17;
- attacks per bar: ours 22, 846 16;
- THE GATE REJECTS REAL BACH: 846 bar 1 has distinct=5, turns=6; our head-gate floors
  are distinct>=10, turns>=5 -- the DISTINCT floor excludes the reference by 2x, so
  every admissible head is twice as busy as the most famous prelude ever written.
  The gate-forced per-bar sweep is the measured residual-harshness candidate.

DIAGNOSTIC (gate bypassed via the sanctioned head= override, no code change): composed
concert_step seed-43 with the CALMEST banded head below our floor (gen5_3033,
distinct=8 turns=9; 22 such heads exist in [5,10) that the floor excludes). Envelope:
lead median 73 / p90 77 / max 81 -- max IDENTICAL to 846's 81. Rendered mechanical at
96 through the chain -> D:/Downloads/fortspinnung_C_43_calm.werck3-a415.wav.

If the ear approves: recalibrate DISTINCT_FLOOR against the Bach ground truth (the
falsifiable-checker ethos -- a gate that rejects the reference is miscalibrated, same
standard as the repetition gate), with the calibration fixtures updated and the
Goodhart/static-bouncer guard re-verified. Commit/merge PARKED; runtests PENDING.

## 2026-07-05 (23:42) — Harshness convicted: composed register + attack lockstep; tessitura-band gate built; 0131 filed

ï»¿Operator verdicts on the chain-vs-music pair: BWV 846 through the identical chain =
"correct, albeit a bit mechanical" (CHAIN EXONERATED: Zell + Werckmeister@415 + room
are fine); our zero-humanisation score render = "harsh, over-emphasised, beginner with
elbows" (the harshness is COMPOSED). Two measured causes + fixes:

1. REGISTER (fixed this batch): our lead top decile rode B5 with a G6 peak vs real
   846's A5 ceiling. Fix = the HEAD-GATE TESSITURA BAND (PreludeForm.head_top_band,
   forms.yaml [6,12] on concert/concert_step): a candidate's HIGHEST bar-1 reach
   across the tour keys must land in the band over the anchor -- selection among
   heads, never a clamp (the tessitura ruling made computable). Register recalibrated
   (concert anchor 70 arch 8 -> 70/5 after probing; _PEDAL_BUILD_RISE 9 -> 6).
   Result, measured across seeds/homes/forms: lead median 66-70 (846: 69), p90 74-76
   (846: 77), peak 78-83 (846: 81). The 0130 range faults and the spacing faults are
   GONE from the wrapper's checker output (0130 stays open: the gate band mitigates
   for banded forms; the compass itself is still unmodelled). Trade-off, documented:
   the banded concert pool = 25 heads (seed variety healthy); concert_step pool = 1
   (gen5_3003) -- widening the step-leg pool is a follow-up.
   WalkMetrics gains `top`; band parsed defensively; falsifiable tests
   (prelude_band_test, 4 pass: malformed band rejects, every-seed peak in envelope,
   impossible band -> L021 throw). Battery 25 pass; lawcheck clean.

2. ATTACK LOCKSTEP (filed as FINDING 0131): 68% of our bass attacks land exactly ON a
   lead attack; real 846 opening has ZERO simultaneous onsets (Bach staggers every
   entry). On a harpsichord each coincidence = a doubled pluck = a composed accent =
   "beginner with elbows". Fix = a displacement scheme in the accompaniment vocabulary
   (own session); ear preview rendered (whole bass +1/32, coincidences -> 0).

Delivered to D:/Downloads (both mechanical score renders, 96 bpm, Zell/W3@415/room):
- fortspinnung_C_43.werck3-a415.wav          (banded register fix)
- fortspinnung_C_43_stagger.werck3-a415.wav  (register fix + the 0131 stagger preview)

Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (23:25) — Chain-vs-music: real BWV 846 through the identical chain + register comparison

ï»¿Operator verdict on the touch renders: MSGen font = "ghastly, electronic crap" (Zell
stays the reference font); Zell touch-fix = "knuckles rather than elbows, but still
terribly harsh". The flat-velocity + legato binding helped; something else is harsh.

THE CHAIN-VS-MUSIC EXPERIMENT (decisive): rendered REAL BACH -- the BWV 846 prelude
opening (samples/bach/521_bwv0846_01.note, 128 notes, its own tempo 73, flat touch) --
through the IDENTICAL chain (Zell, Werckmeister III @415, chamber). Plus our piece's
SCORE .mid (zero humanisation) through the same chain as the humaniser-free anchor.

REGISTER FACTS (the leading suspect): BWV 846 opening median pitch 69 (A4), 90th
percentile 77 (F5), max 81 (A5). OUR fortspinnung_C_43: median 71, 90th percentile 83
(B5), max 91 (G6, over the instrument compass -- finding 0130). Our top decile lives a
fourth ABOVE Bach's, sustained in running 16ths -- top-octave harpsichord is glass. The
musical fix and the 0130 compass fix are the same move: bring the soprano
anchor/arch/ramp down (concert register profile).

Delivered to D:/Downloads:
- bach_bwv846_ref.werck3-a415.wav       (real Bach, identical chain -- if THIS is
  pleasant, the chain is exonerated and our register is convicted; if this too is
  harsh, the chain is guilty)
- fortspinnung_C_43.werck3-a415.wav     (our piece, ZERO humanisation, same chain)

Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (23:18) — Elbow verdict: touch isolated (flat velocity + legato binding); Zell vs MSGen diagnostic renders

ï»¿Operator verdict on the 96+room renders: "all of them sound like he's playing with his
elbows, 2 performances like that and the harpsichord is destroyed." Diagnosis:

MEASURED: the score .mid is flat velocity (68 lead / 58 bass) with 100% gates; the
humaniser turns that into velocities 49-78 (accents to 78) and gates cut to median
0.83-0.88 -- every 16th re-attacks with a gap at ~7 plucks/s. On the Zell font that
reads as striking-FORCE variation + attack-dominated texture = the elbows. Root: the
touch knobs in data/humanisation/instruments/harpsichord.yaml (velocity_min 38 /
velocity_max 102, default_gate 0.88, fast_passage_gate 0.85) were calibrated to the
OPERATOR'S OLD PLAYER's soundfont (the file's own comment: "This soundfont DOES render
velocity as dynamics") -- a listening condition that no longer applies. A real
harpsichord has NO velocity dynamics; expression is time, not force.

DIAGNOSTIC (scratchpad transform, not shipped code): keep the humaniser's TIMING
(agogics/rubato/leans) verbatim; replace TOUCH with harpsichord physics -- flat
per-voice velocity (the score baseline 68/58) and runs bound to near-legato (98% of
the inter-onset gap; 95% on repeated pitches). Verified in the transformed mid.

Delivered to D:/Downloads (both 96 bpm, room, Werckmeister III @415):
- fortspinnung_C_43_touch.human.werck3-a415.wav        (touch fix, Zell)
- fortspinnung_C_43_touch.human.msgen.werck3-a415.wav  (same mid, MuseScore GM font
  -- isolates the Zell attack character)

If the ear approves the touch, the CANONICAL fix lands in the harpsichord humanisation
profile (narrow velocity window + legato gates), superseding the old-player calibration
-- with the shared-profile blast radius (minuet et al.) called out for re-audition.
Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (23:06) — Harsh/fast verdict: tempo passthrough + chamber reverb; seed-43 re-rendered at 96

ï»¿Operator verdict on the first Werckmeister WAVs: "too fast, not very pleasant to listen
to, harsh, lacks fluidity." Diagnosis + directed re-render:

MEASURED (not clipping, not velocity): peaks -12.5 dBFS, zero clipped samples,
velocities 49-78. The .human.mid carries NO CC (no reverb sends) -> the render was a
near-dry close harpsichord at 8.9 notes/s (tempo 112). Harsh/stiff = dry + fast;
the 0130 over-compass plinks compound the top end.

Directed moves (target in words -> two knobs, no trial-and-error batch):
- TEMPO: compose_fortspinnung gains a tempo_bpm passthrough (driver.compose already
  had the override; playback-only, notes identical, humanisation ms-nuances recomputed)
  + --tempo on tools/fortspinnung_audition.py. Re-composed seed-43 C+Am at 96
  (the genre yaml stays 112 until the operator rules).
- ROOM: tools/tuned_render.py now renders with a gentle chamber (room-size 0.55,
  damp 0.35, width 1.0, level 0.75; fluidsynth defaults were room 0.2 = near-dry),
  with an Unknown-setting guard so a bad option name throws.

Delivered to D:/Downloads (all Werckmeister III @415, humanisation 0.35, Zell):
- fortspinnung_C_43.human.werck3-a415.wav  (96 bpm + room)
- fortspinnung_Am_43.human.werck3-a415.wav (96 bpm + room)
- fortspinnung_C_43_t112.human.werck3-a415.wav (112 + room -- isolates tempo vs room)

Lawcheck clean (fortspinnung_compose, fortspinnung_audition, tuned_render);
model+tuning tests 8 pass. Commit/merge still PARKED; runtests.cmd PENDING.

## 2026-07-05 (22:56) — Werckmeister III @415 tuned-render path + seed-43 audition WAVs

ï»¿Operator audition request for the seed-43 renders: Werckmeister III, A4=415 Hz,
humanisation 0.35. Built the tuned-render path and delivered WAVs to D:/Downloads.

- data/tuning/werck3.scl saved verbatim (operator-supplied; centred on C).
- tools/tuning_scl.py (pure core): .scl parser (defensive; description line may be
  omitted; non-octave/non-12 scales throw) + key_cents -- the 12 tonic-relative
  offsets laid across all 128 keys as ABSOLUTE MTS cents, anchored so key 69 sounds
  exactly the master A4 (temperament + pitch standard in one table) + the fluidsynth
  command-file emitter (tuning/tune x128/settuning x16).
- tools/tuned_render.py (shell): fluidsynth -f <commands> -F wav; reuses lab_core
  (FLUIDSYNTH_DIR discovery, soundfont list, silent-preset fallback -- Zell sits at
  program 0, serenda mids select 6). Defaults: werck3.scl, A4=415, Harpsichord_Zell.
- tests/tuning_scl_test.py: canonical Werckmeister offsets, A4-anchoring exact,
  octave-invariance, ET-at-440 == MTS default, + 6 rejecting fixtures. 5 pass;
  lawcheck clean.
- VERIFIED IN THE AUDIO (Goertzel probe on a rendered A4+C4 mid): A4 = 415.25 Hz,
  C4 = 248.50 Hz (Werckmeister C at 415; ET-415 would be 246.8, ET-440 261.6) --
  the -f tuning applies before playback and survives the program remap.
- Humanisation 0.35 = the genre yaml value (fortspinnung.genre.yaml
  humanisation_intensity: 0.35), so the existing .human.mid ARE the requested
  intensity; no re-humanisation needed.

Delivered: D:/Downloads/fortspinnung_{C,Am}_43.human.werck3-a415.wav (47-51 s,
non-silent, 44.1 kHz). Awaiting the operator's ear.

Branch state unchanged otherwise: commit/merge still parked (operator "not yet");
runtests.cmd PENDING.

## 2026-07-05 (22:43) — Seed picks the form (tie disposition) + repetition-gated wrapper; finding 0130 compass overshoot

ï»¿Operator ear verdict on the per-leg engine A/B: "all 3 are nice, i can't say X is better
than Y" -- a TIE. Disposition (operator ruling, same conversation): concert_step is kept
ALONGSIDE concert as an ear-approved equal, and the GENRE'S SEED NOW PICKS THE FORM as
well as the head (fortspinnung_plan.PRELUDE_FORMS, seed % 2: even = concert -- so the
approved seed-42 renders are unchanged -- odd = concert_step). Seed variety now reaches
the harmonic gait, completing the "surface variety is not real variety" arc for this knob.

Also wired the pre-audition repetition gate into tools/fortspinnung_audition.py (every
render to Downloads is gated -- the wrapper path was missing it).

Wiring test added (prelude_leg_engine_test.check_the_genre_seed_picks_the_form): the
odd-seed tower run equals the explicit concert_step compose, same-run equality (a
plumbing invariant, not a byte-pin). 17 tests pass; lawcheck clean.

Rendered the odd-seed shipped experience to D:/Downloads: fortspinnung_{C,Am}_43
(.mid/.human.mid/.note), repetition gate clean.

FILED FINDING 0130 (medium, PRE-EXISTING ON MASTER, confirmed @9c0e106): the concert
register + pedal ramp + wide gate-favoured heads exceed the harpsichord compass --
pitches 91-93 above the checker ceiling 89 in ~half the seeds (concert s47/48/50 top 91;
step s42/44 reach 93), all in the dominant-pedal build. The seed-43 Downloads renders
CONTAIN these (audible as very high climax notes). Root: the tower has no physical-
compass concept; candidate fix = a gate-level headroom criterion (selection, no
clamping). NOT fixed in this branch -- a design decision for its own session.

Commit/merge still PARKED (operator: "not yet"). runtests.cmd PENDING.

## 2026-07-05 (22:22) — Root (i) per-leg engine wired + 9.1 legality validator; concert_step A/B rendered

ï»¿Wired the half-plumbed per-leg engine knob (forms.yaml leg engine: -> PreludeForm.leg_engines
was parsed but never consumed): compile_prelude(leg_engines=...) now gives each journey leg its
own harmonic motor, and gated_head judges each key UNDER THE ENGINE ITS LEG RIDES (score =
render, the #0125 principle; uniform forms reduce to the old key-only gate -- proven inert:
the wrapped concert genre .note is byte-identical to master @9c0e106).

Section 9.1 legality ships as data + validator, falsifiable (prelude_leg_engine_test, 6 pass):
- engines.yaml gains a REQUIRED spinning: bool per engine; a cadential oscillator
  (pedal_point, imitation_restate) is legal only as the OPENING leg (the BWV 775
  establishment device) -- asserted at parse (forms_legality.py, called from parse_form)
  AND at compile (compile_prelude).
- per-hop bend-root existence at the parse seam (exact per-repeats alignment stays plan._leg);
  final-leg circle must close on degree 1.
- Deviation from the 9.1 letter, documented in the plan doc: the specced "no interior V->I
  step in the leg's own key" checker would reject the shipped fifths wheel itself (mid-spin
  5->1 at every elided seam); the delivered invariant is positional.

A/B candidate for the ear: forms.yaml concert_step = concert with the supertonic-minor leg
(Dm in C and in Am) riding descending_step -- the BWV 779 rosalia under the leg's sparse
carrier-swap dialogue: chord roots step down 4-3-2-1, the bass walks the root line, the
follow steps transpose the running cell one degree per chord. concert stays the genre's
shipped recipe; UNMERGED until the ear rules.

Renders to D:/Downloads/legengine_audition (repetition gate clean on all 6):
- PURE A/B, same head gen5_3110: concert_C.mid vs step_C_samehead.mid (and _Am pair).
- As the genre would ship (per-leg gate re-picks the seed head): step_C.mid, step_Am.mid.

Also: filed finding 0129 -- tests/prelude_evolved_test.py fails ON MASTER (pre-existing):
the evolved span assertion still expects the old close_pac 1/2 but the fix D session gave
evolved pedal:8 which bundles the cadential_close. Exactly what the pending runtests.cmd
runs would have caught.

Verification: prelude/fortspinnung battery 112 passed / 1 skipped / 1 failed (= the
pre-existing 0129); lawcheck clean on all touched files; wrapped-pipeline .note byte-equal
to master; workflow validate.py OK. NOT committed (awaiting approval). runtests.cmd PENDING.

## 2026-07-05 (18:44) — fix C + interior variety + operator's target-register/seed workflow (all ear-approved)

Audition-shaped iteration on the FortspinnungModel prelude (all operator-approved by ear).

fix C (applied dominants, S13): each interior ii->V is chromaticised to V7/V via a
length-preserving _BEND re-key in compile_prelude (plan._weave_applied) -- locally
diatonic, warranted, no period.py/scale.py touch.

WORKFLOW RULING (operator, emphatic): NO byte-identical tests; register/tessitura are
adjustable SOFT TARGETS that guide the engine (it re-gates the head and re-composes),
never clamps or byte-shifted copies; he judges each audition subjectively. Removed the
byte-identity test; saved the ruling to memory (tessitura-targets-not-byte-identity).

Register: new `concert` register profile (engines.yaml) -- soprano ~ C4-C6 (arch=9 so the
climax reaches C6), bass ~ E2-B3 -- reached via a `register`/`form` engine rewrite, not a
shifted copy. Tempo set to 112 (the genre defaulted to a slower 96).

Seed variety: gated_head now picks among ALL gate-passing heads (52 sing across the C tour)
by the seed -- a different seed is a genuinely different (still gate-clean) prelude, and it
breaks the best-margin Goodhart family (#0125). A005-clean (seeded, deterministic per seed).

Carrier-swap: accelerating + jittered (textures._swap_leads) -- long lead stretches at the
opening shrinking toward the climax, seeded jitter, so the trade quickens into the arrival
instead of "every N chords". Operator: "gives the impression the piece speeds up, neat."

Climax approach: the dominant leg turned from a static verbatim walking spin into a
TIGHTENING carrier-swap (sparse dialogue) + shortened (final_repeats=1) -- fixes the
bars-16-19 repetition (finding 0123). The wrapper now has its OWN `concert` form.

Verification: functional tests pass (byte-identity dropped per ruling); lawcheck clean;
existing forms/goldens untouched (all new work is gated default-off / new profiles). NOT a
byte guard run -- runtests.cmd + the byte-identity corpus guard PENDING (flagged, not run).
Ready to integrate (operator approved merge/prune/ff).

## 2026-07-05 (16:15) — fix A v1 — the widening-climax bass descent (ear-approved)

Built + operator-approved the interior widening-climax bass (prelude_refactor_plan.md
fix A, S12). Grounded in BWV 939 (the real structural bass descends in register and
parks on the dominant pedal while the upper voice climbs = the widening climax).

Implementation (executor-level, byte-breaking, gated): across the climax build the
interior bass transfers DOWN an octave (arch.bass_widen_drop -> prelude._widen_bass),
widening the span toward the dominant -- the soprano climbs (fix B), the bass sinks
to meet the doorstep pedal. Range-CLAMPED to the register bass floor: the boxed 'low'
profile (figure floor 52, bass already at 31) has no room for a full drop, so only the
higher climax-region bass sinks (mean 42.7 -> 38.9, no subcontra). bass_climax default
False = byte-identical (tower goldens 24 passed/1 skipped); the fortspinnung genre
wrapper enables it.

Chose the executor level (prelude.py) over threading through render_chord, which
SIDESTEPS the period.py M008 debt #0127 AND the pedal-octave-rock coupling entirely.

Operator ear-verdict: "subtle, but yes, the bass widens, approved." The subtlety is
the register constraint; a bolder widening (wider register profile / soprano arch
amplitude) + multi-bar interior pedals + the fuller per-step trajectory are deferred.

Rendered A/B to D:/Downloads (fixA_audition/{base,fixA}_{C,Am}.mid) + the full
humanised pipeline (fortspinnung_{C,Am}_42.human.mid). Repetition gate clean.
Lawcheck clean on all touched files. NOT merged to master. runtests.cmd PENDING.

## 2026-07-05 (15:18) — 1a.1 FortspinnungModel registry wrapper (2-voice, byte-identical)

Built the FortspinnungModel behind a new `fortspinnung` genre, wrapping the
self-contained fortspinnung tower through compose() (prelude_refactor_plan.md
item 1a.1, finding 0124). The prelude now gains dynamics, `.note` engraving and
`.human.mid` humanisation for the first time.

Tower edited ZERO. Glue: composition_model/fortspinnung_{plan,sections,grid,
render,model}.py + data/genres/fortspinnung.genre.yaml + registry/formal_planner
entries + src/fortspinnung_compose.py + tools/fortspinnung_audition.py.

- render_body emits the tower's exact events as Notes -> byte-identical composed
  pitches (fortspinnung_model_test pins them vs compose_full_prelude).
- Modulating HarmonicGrid: one slot per PlanStep (chord pcs from step_chord so the
  chromatic warrant matches the sounded harmony) + a padded close slot; per-event
  degree derived from the slot local key.
- plan_spine returns ZERO shared cadences (the tour's own close is the single PAC)
  via a fortspinnung coverage invariant (falsifiable: a gap raises).
- Emergent tour length reconciled by pre-computing total_bars.

Scope: wraps voiced=False (strict 2-voice). voiced=True packs a sustained dyad
into the bass -> a latent 3rd voice the shared monophonic-voice checker (D008)
rejects -> filed finding 0128 (operator ear-call: 2-voice-clean vs 3-voice).

Verification: 4 new tests pass; tower goldens 41 passed/1 skipped (untouched);
lawcheck clean on all new/edited files. Rendered fortspinnung_{C,Am}_42.human.mid
to D:/Downloads. NOT committed (awaiting operator approval). runtests.cmd PENDING.

Bob (perceptual): unheard by me this pass -- rendered to Downloads for the
operator's ear; 1a.1 changes no pitch, only adds the performance layer.
Chaz (architectural): the tower stays a pure self-contained core; the wrapper is
a thin adapter in the model layer speaking common.domain currency, so the genre
seam and the shared pipeline arrive without perturbing the tower or the corpus.

## 2026-07-05 (14:23) — Fix batch: forms-delete + #117/#126/#127-gitdate; #122/#123 left open

Batch of items in worktree s/fixbatch-jul05, off master @c3b0ac8.

DONE (byte-safe, merged to master):
- forms.py facade DELETED (operator request "refactor the forms.py mess and
  delete it"): the M008-sweep 30-line re-export shim is gone; its 5 importers
  now import directly from forms_recipe (PreludeForm/Station), forms_parse
  (parsers), forms_load (load_form/form_names). Two doc-drift mentions fixed.
- #0117 IMPLEMENTED: the dead PAIR_SPIKE_SINK tractability instrumentation
  removed from solver_pair.solve_episode_pair and the episode_solver forwarding
  facade (PEP-562 __getattr__, _FacadeModule, now-unused imports). Byte-identical:
  corpus byte-identity guard 4/4, 62 episode-solver tests green.
- #0126 IMPLEMENTED: the walking bass no longer asserts when an engine chord
  root leaves the harmonic-minor ladder (natural-minor bVII, G in Am). The ladder
  admits the chord tones it must seat; the seat sounds the REAL root, not a
  substituted scale tone. Byte-identical for the diatonic default forms (any input
  that would change the ladder is exactly one the old code asserted on). Falsifiable
  fixtures added (bVII walk renders + seat sounds pc 7; _seat rejects an off-ladder pc).
- #0127 secondary sub-item IMPLEMENTED: gitdate.add_date passes the file's ABSOLUTE
  path as the pathspec (git anchored in the file's own dir), so a repo-root-relative
  path resolves regardless of cwd -- no more silent fail-open grandfathering a manual
  lawcheck_run.py pre-check. Two falsifiable fixtures exercise the real git query.
- episode_solver.py em-dashes -> ASCII (L019 touched-file compliance).

LEFT OPEN (operator ruling this session): #0122 (seam parallel veto) and #0123
(verbatim interior laps) -- both low-severity, output-changing, ear-gated design
forks (#0122 carries a documented hazard: dodging a seam parallel can force a
worse octave leap). Best decided at the console with the ear.

Bob (perceptual): nothing to audition -- every merged change is byte-identical for
the default/corpus output or lives outside the render path (dead code, a facade
delete, a lint-tool fix). No musical delta.

Chaz (architectural): net -152 LOC. Removes a dead instrumentation path woven
through the 2-voice hot loop, an M008 re-export facade, and a lawcheck fail-open
that masked manual size pre-checks. The #0126 ladder gains a principled seam
(extra_pcs) preserving R015 and the byte-identity of diatonic forms. An adversarial
3-dimension review returned zero confirmed findings.

runtests.cmd PENDING (full suite not run this session).

## Scope & result
- 73 files originally violated M008 (65 modules >80 SLOC, 72 functions >30 SLOC;
  worst: episode/solver_path.py 446 SLOC / _find_path 396).
- 69 files REFACTORED to compliance (facade pattern: public API kept importable
  from the original module path; private helpers / decomposed function blocks
  moved into new globally-unique sibling modules, each itself M008-clean + fully
  Tier-1 clean). ~300 new sibling modules created.
- Final full-tree M008 lawcheck (forced-new/retroactive) = 8 lines, ALL in the
  4 documented exclusions below. Every other file complies.

## 4 documented exclusions (sensible-decision, NOT refactored)
- episode/solver_path.py (_find_path) + episode/solver_pair.py (solve_episode_pair):
  episode DP beam-search HOT LOOPS. M008 decomposition inserts per-iteration
  cost-helper calls -> MEASURED 3.2x slower on solver_path (67ms->211ms), tripping
  the existing 100ms perf guard (check_solve_12_position_under_100ms). Byte-identity
  WAS achievable (16000-case diff, 0 mismatch) but the core-solver perf cost is
  unacceptable; a 396-SLOC hot-loop function cannot reach the 30-SLOC cap without
  call overhead. Reverted both, left grandfathered.
- subject_generator/subject_stats.py + exordium/exordium_checker.py: standalone
  print()-based CLI dev-tools (no pipeline importers). L016 (no-print) is categorical
  (not gitdate-gated), so M008-splitting retains/relocates legitimate CLI print() and
  the pre-commit hook categorically rejects it. Left grandfathered.

## Verification (operator's "baseline + post byte-identity" mandate)
- On-path (minuet, chaconne, prelude): committed byte-identity guard -- byte-identical .note.
- Off-path (imitative: fugue_2, invention x2, full): a BRANCH-LOCAL byte-identity harness
  (tests/offpath_byte_guard_test.py + goldens) built for the sweep after confirming the
  imitative .note is deterministic. Byte-identical throughout. NOT integrated to master
  (imitative-golden-deletion ruling stands); removed with the worktree.
- tracer/humanisation (rendered trace-off/humanise-off by both guards): unit tests +
  per-agent AST-identity/differential proofs.
- Every agent proved its file byte-identical: AST source-segment identity for verbatim
  moves + large differential batteries for decomposed functions (HEAD-vs-refactored exact
  output; e.g. solver_pair 500k, tempi 3.7M, objective 168k cases -- 0 mismatches).
- Per batch: byte-identity guard + targeted tests green before each commit. 14 commits
  on branch s/m008-retro (pilot + B1..B14).

## Bob (perceptual)
Nothing to hear: the engraved .note is byte-for-byte identical across every genre.
A pure structural refactor changes no note/duration/octave/ordering -- no perceptual delta.

## Chaz (architectural)
Pure size/cohesion refactor. Each oversized module -> re-export facade over cohesive
siblings; each oversized function -> <=30-SLOC helpers threading explicit kwargs+returns
(no closure/mutation across boundaries), preserving evaluation + float-accumulation order.
Public import surfaces unchanged, so no caller edited. The two DP solvers were excluded
because inner-loop extraction is a measured perf regression, not a cohesion win. Two
print-CLI tools excluded because M008 there collides with categorical L016.

## Pending
- Full suite (runtests.cmd): running as final regression gate vs 4 pre-existing baseline
  failures (common_testing_builders, key_journey_resolver + sg_rhythm_enum filenames_unique
  [pre-existing engine.py dup], prelude_evolved magnitude-rider).
- Operator approval for master ff + maurice reconcile + worktree prune (2026-07-03 ruling).

## 2026-07-05 (03:51) — M008 retroactive sweep across src (69 files, byte-identical)

Applied law M008 (module <=80 SLOC, function <=30 SLOC) RETROACTIVELY across the
whole source tree, per operator directive. Done with ~60 subagents in batched
waves to preserve orchestrator context; every change byte-identity verified.

## 2026-07-04 (23:31) — Structural dominant-pedal build + ta-da-DAAH cadence (846 ending, fix A/D)

Branch s/leaping-heads. Operator ear-APPROVED the 846 ending on the mixed form;
approved merge+prune. This closes the bass thread's first slice.

Grounded in bach.db (operator authorized): dissected the structural bass of
BWV 846 (octave-descent bass -> 8-bar DOMINANT PEDAL climax -> tonic-pedal
close), BWV 939 (miniature: figure -> 4-bar dominant pedal -> ta-da-DAAH close),
and the little-prelude set. Two findings drove the build:

1. The dominant pedal ALREADY EXISTED as the doorstep lock (ending.lock pins
   bass:5, V7<->I6/4, 846-grounded) -- but it LIQUIDATED (pulse + settle_to +
   solo_tail thinned it). Operator wanted it to BUILD (846 climax).
2. Simply LENGTHENING it LOOPS: ride_slots re-seats every V (and every I) at the
   same anchor, so the figure repeats a 2-chord cell -- the repetition gate
   flagged a 4x loop. A real 846 build needs the UPPER VOICES to RISE.

Build (fix A dominant-pedal slice, form-specific so grand/leap_slots are
byte-identical):
- forms.py: optional `pedal:` form field (V7<->I6/4 swing count); full_prelude
  _lengthen_pedal stretches ending.lock to it. evolved sets pedal:8 (~5 bars).
- lock leg -> sustained held low pedal (was pulse), no solo_tail/settle_to (the
  figure churns the whole way).
- prelude.pedal_ramp_anchor + _PEDAL_BUILD_RISE=9: a register RAMP climbs the
  soprano (~G4->F6) over the held low pedal across the pedal -- the 846 rising
  upper voices; also DE-LOOPS it (each swing re-seats higher). Figure-only:
  render_chord gains a figure_anchor override; the bass and voicing-spine floor
  stay low. Gate clean on C/Am/G.

Cadence (fix D, operator "we need a ta-da-DAAH"): period.cadential_close breaks
the perpetual figure into block chords -- cadential six-four (TA) -> V7 with the
leading tone (DA) -> a FULL whole-note tonic spread (DAAH) where the pedal bass
resolves 5->1; soprano falls 3-2-1 (harmonic-minor leading tone in minor keys).
Grounded in BWV 939/846 (both close on a full held tonic, not two notes).
Bundled with the pedal (cadence = recipe.pedal is not None), so grand keeps the
bare close_pac.

Also raised: the 2-against-1 raw-MIDI balance (a bass dyad drowns a lone
soprano) is the audition's flat velocity; humanisation/dynamics.py already has
the melody-balance + contour terms to fix it, but the prelude bypasses compose()
(#0124) so it is not wired -- resolves for free when #0124 lands. Filed #0126
(walking bass leaves the harmonic-minor ladder) earlier this session.

Verification: lawcheck clean on all touched .py; validate.py OK; renders clean
(no repetition warning) C/Am/G; grand/leap_slots byte-identical (pedal=None ->
no ramp/cadence). Tests ADDED (prelude_pedal_build_test.py: pedal lengthen,
ramp rise, ta-da-DAAH structure, grand-untouched; forms pedal-field guard).
runtests.cmd PENDING.

## 2026-07-04 (18:05) — Kopfmotiv fix, iteration 2: open expanded + move when contracted (ear)

Branch s/leaping-heads. Operator auditioned iteration 1 and gave two ear fixes;
both landed. Still ear-gate PENDING; nothing merged.

The single-rider head_figure model (iteration 1) was the wrong shape for a MIXED
form -- it gated the head only under the slot rider, so the gate picked wide
pure-oscillation heads (max distinct+turns) that the CLASSIC rider on the
dialogue legs collapses to a one-pitch tremolo (kopf_leap_mixed_G opened G x6).
Replaced with a DERIVED, per-leg model:

- head_figure REMOVED. PreludeForm.head_riders() derives the distinct riders the
  legs render the head under (a dialogue leg -> classic; a static leg -> its own
  (slots,gain) figure). gated_head requires a candidate to SING (full gate) under
  the WIDEST rider AND merely MOVE under each narrower one.
- head_gate.moves() = the relaxed floor for a narrower/contracted rider: turns>=5
  AND no re-strike, distinct DROPPED ("staying narrow is fine but it must move" --
  operator). The widest rider still gets passes_gate (full).
- Result: grand (one classic rider) byte-identical; leap_slots (one slot rider)
  legible throughout; evolved (mixed) reads as a Kopfmotiv on the wide static legs
  yet cannot hammer a pitch on the narrow dialogue legs. Feasible: 185-228 heads
  per tour pass BOTH riders full; ~360-450 sing-slots + move-classic.

Fix 1 "it must start expanded": evolved's leg order now opens with a static SLOT
leg (held tonic pedal + wide Kopfmotiv, solo then pedal), the two dialogue
contractions in the MIDDLE, a suspension climax, then the lock. (Opening on
walking threw in A minor -- the walking bass leaves the harmonic-minor ladder on
the bVII chord; filed #0126; opened on held instead.)

Fix 2 "when fully contracted it must still move": the moves() half above. Mixed
now gates C (-10,+30,-5,+20), Am/G (-10,+30,-5,+30) -- wide under slots, and under
classic distinct 9 (narrow) but turns 12 / no restrike (moving). No G-hammer.

Re-rendered grand + leap_static (unchanged) + leap_mixed (fixed) for C/Am/G to
D:/Downloads/kopf_*.mid; repetition gate clean. lawcheck clean on all touched
files; validate.py OK; new finding #0126 filed. runtests.cmd PENDING (updated:
fortspinnung_forms head_riders test, prelude_evolved moves-under-classic assert,
prelude_head_gate slot fixtures, prelude_journey leaping-space test).

BOB (perceptual): the mixed prelude now announces the Kopfmotiv WIDE from bar 1 --
in C the lead sings G4 E4 E5 C5 G5 over a held tonic pedal, a bold rocking arc --
then breathes down into the two conversational (dialogue) legs, which are NARROW
but keep moving (no stuck pitch), and swells back to a suspension-laden climax
before the liquidating lock. The all-static leap_slots stays uniformly wide (the
Kopfmotiv legible on every leg, less breathing). Between them the operator now
has: mixed = more tessitura variety, all-static = more consistent legibility.

CHAZ (architectural): the model is now honest for heterogeneous forms -- the gate
is DERIVED from the legs (head_riders) and enforces "sing under the widest rider,
move under the narrower ones," so score = render holds per leg even when a form
mixes riders. head_figure (a single declared rider) could not express that and is
gone; the space, gate and render are one derived fact. The two-tier gate (full vs
moves) encodes the operator's "expanded must sing, contracted must move" directly.
Byte-safety is preserved because a single-rider form reduces to the old gate. The
Goodhart lever (margin maximisation) remains -- named, not patched.

## 2026-07-04 (17:32) — Kopfmotiv fix: leaping head vocabulary + gate under the magnitude rider (#0125)

Branch s/leaping-heads (off master @74fc2d8). Closes finding #0125 (disposition
-> implemented). Ear-gate PENDING (operator judges by ear); nothing merged.

The coupled fix, parameterised BY THE FORM so grand stays byte-identical:

- head_space.enumerate_heads(notes, leaps=False): keeps the stepwise _STEP_MOVES
  (classic default, byte-identical) and adds _LEAP_MOVES =
  (-30,-20,-10,-5,0,5,10,20,30) -- the operator's step/3rd/5th/7th set. Leaping
  space = 9^(N-1) (6561 for N=5), a strict superset of the stepwise space.
- head_gate.walk_metrics/good_keys gain fig: StepFigure = CLASSIC. When
  fig.slots the gate rides slot_figure.ride_slots at the form's gain (per-chord
  re-seat, no follow-threading -- exactly render_chord's static-slots branch):
  a head is scored the way it will sound. Floors (distinct>=10, turns>=5, no
  re-strike) carry over unchanged; measured over the leaping space under the
  slot rider they still reject bouncer/sweep/staller (603 of 6561 clear the C
  tour). Falsifiable slot fixtures added.
- PreludeForm.head_figure (default CLASSIC) couples space+rider: grand (CLASSIC)
  is byte-identical, a slots form draws a leaping Kopfmotiv gated the way it
  renders. Defensive load-time guard rejects a slots head_figure no leg rides.

Two audition candidates repurpose the two known-squashed demo forms by giving
each head_figure {slots,gain:2}: leap_slots (all-static, one rider, Kopfmotiv
legible throughout; drops dialogue) and evolved (mixed, keeps dialogue, Kopf-
motiv collapses on dialogue legs). Rendered grand + both for C/Am/G to
D:/Downloads (kopf_*.mid); repetition gate clean on all 9. Gated heads differ
per key: C (-10,+30,-10,+20), Am (-10,+30,-10,+30), G (-20,+30,-20,+30).

Verification: lawcheck clean on all 8 touched files; validate.py 120 findings
valid; pipeline renders all 9. runtests.cmd PENDING (targeted tests updated:
prelude_journey/head_gate/forms/evolved). Byte-identity of grand is by
construction (classic path textually unchanged) + the forms golden test.

OPEN (not weakened): gated_head maximises the distinct+turns margin, so every
winner is a wide leap-oscillation (Goodhart -- score is a floor not a target).
If the ear finds them samey, refine selection among gate-passers toward contour
variety. Filed as follow-up, not patched.

BOB (perceptual): the opening finally reads as a Kopfmotiv, not a scale
fragment. In C (leap_slots) the lead sings G4 E4 E5 C5 G5 -- a rocking arc with
a bold octave leap in the middle -- then spins that same shape down the wheel
(F C C A F / F D D B F), so the motif is IDENTIFIABLE and it travels. Am opens
wider (A4 E4 E5 C5 A5, two big leaps) and G alternates fifth-drops (G4 B3 B4 D4
D5): three distinct openings. The honest worry: all three share the "drop then
big-leap-up" family because the gate picks the widest reach; whether they sound
GENUINELY different, or samey in gesture-type, is the operator's call. The mixed
form (evolved) states the leap on the still legs and paraphrases it as a plain
arpeggio through the two conversation legs -- a legibility gap the all-static
form does not have.

CHAZ (architectural): the fix is one coupled move made byte-safe by pushing the
coupling into data (PreludeForm.head_figure), so the space, the gate rider, and
the render rider are one knob per form. That restores head_gate's load-bearing
invariant -- score = render -- PER FORM rather than breaking it globally: grand
keeps classic-space + classic-rider (untouched), a slots form gets leaping-space
+ slot-rider (consistent). The all-static candidate honours the invariant across
the whole piece; the mixed candidate honours it only on the static legs (the
dialogue legs render a classic collapse the gate did not judge) -- a deliberate,
documented weaker guarantee, which is exactly the trade the audition puts to the
ear. Two smells named, not patched: gated_head's margin-maximisation is a
Goodhart lever (score-as-target), and head_outline still reads the classic
rider on the audition path (A009 upward dep, pre-existing).

## 2026-07-04 (16:49) — Prelude tuning: magnitude-rider gain knob (gain 2 approved); Kopfmotiv finding #0125

Continuation of the same-day prelude-refactor session (recipe->data, directed
climax, magnitude rider). Operator ear-tuning of the magnitude rider:

- Added a `gain` knob to StepFigure / slot_figure.ride_slots (default 1 =
  faithful magnitude, byte-identical). The magnitude rider walks the DIATONIC
  ladder, so at faithful width it is inherently narrower than the classic
  rider (which skips CHORD tones); the operator heard gain 1 as "too small,
  squashes everything -- can't hear the magnitude effect". A gain widens every
  move by the same factor, preserving the step-vs-leap RATIO (the head's
  character) while spreading toward the classic tessitura.
- Full-prelude sweep on hand-built LEAPING heads: gain 1 avg bar span ~11
  semitones, gain 2 ~14, gain 3 ~21 (classic ~18-24). Operator verdict: gain 2
  is the CLEAR WIN (gain 3 over-widens and occasionally flattens a small step
  to a repeated note). gain 2 baked into the evolved + leap_slots forms.

- The A/B demo forms leap_classic / leap_slots (all-static, so the rider is the
  only variable) render a supplied head via the new compose_full_prelude `head`
  override -- the seam a leaping-head source will use.

BOB (perceptual): on a leaping head the magnitude rider (gain 2) PRESERVES the
head's shape -- a triadic arch stays an arch, a leap-then-scale stays that --
where the classic rider flattens every head into one generic wide arpeggio.
The classic rider's "collapse" is doing real width/legibility work for the
running-16th idiom; the magnitude rider's value is CHARACTER, and it only
appears when the head HAS character (leaps). Operator's headline result for the
session: "when I hear the first 2 bars I can't predict the rest of the piece at
all any more" -- the plan's core predictability complaint, defeated.

CHAZ (architectural): gain is a clean per-figure data knob (StepFigure.gain,
forms.yaml `gain:`), default 1 byte-identical, validated (>=1, slots-only). The
`head` override on compose_full_prelude is a small general seam (a caller may
supply its own head) that the future leaping-head source plugs into. Finding
#0125 records the root design defect the operator identified: the generated
head space is all-stepwise because it was built FOR the collapsing classic
rider -- which contradicts head-as-Kopfmotiv (a Kopfmotiv is defined by a
characteristic interval, usually a leap). The fix (extend _MOVES with leaps +
gate under ride_slots) is the identified next thread.

COMMITTED this session (operator approval 2026-07-04): the byte-safe
foundation + directed climax + magnitude rider + gain, integrated to master.
runtests.cmd still the operator's call.

## 2026-07-04 (15:51) — Prelude refactor: recipe->data, directed climax, magnitude rider (Phase 1a/1b/2 partial)

Branch s/prelude-refactor. Implemented a coherent, tested slice of
docs/Tier3_Design/prelude_refactor_plan.md -- the two highest-audible
predictability defeats on a byte-identical data-driven foundation. Auditions
rendered to D:/Downloads (prelude_{grand,evolved}_{C,Am,G}.mid) for the
operator's ear-judgment.

WHAT LANDED (all lawcheck-clean; 90 fortspinnung/prelude tests + 6 new
tests green):
- 1a.3 recipe -> data: engine/register/major+minor tours/texture map moved
  from full_prelude.py Python constants into forms.yaml behind a falsifiable
  loader (forms.py). The `grand` form reproduces the old constants
  byte-for-byte (proven: fortspinnung_forms_test + all prelude goldens green).
- 1a S9.2 arch-monotonicity invariant: explicit + tested + falsifiable
  (prelude_arch_test) -- the arch only ever raises the figure, so a directed
  climax cannot silently kill a suspension chain.
- 1b fix B directed climax: arch_anchor gained an opt-in peak/plateau
  (byte-identical when unset). The register now climbs across the whole
  journey to a broad apex at the doorstep (last pre-lock chord, in the
  dominant) and dissolves to base across the lock. Only-raising by
  construction; lock stays at base so the operator-approved low pedal
  liquidation is untouched. Live+falsifiable (prelude_climax_test).
- Phase 2 root(ii) magnitude rider: the already-built static-only ride_slots
  wired into a NEW `evolved` form (grand tour + slots on ornament/walking/
  pulse legs). grand stays pristine for A/B. Same note-count => harmonic
  rhythm unchanged; contour follows real mined intervals (236 differing MIDI
  bytes vs grand). Dialogue legs keep the classic surface by construction.

BOB (perceptual / correctness only):
The ending now dissolves lower and cleaner -- the lock settles onto the low
base register, the directed shape reads as "winding down to the close." The
climb toward the dominant is present but GENTLE: the arch amplitude is only
+-4 semitones and the dialogue legs already send the running line high early
(soprano top reaches 72 by chord 7), so "peak at the dominant" is subtle --
its clearest audible gain is the low lock settling, not a dramatic widening.
The magnitude rider changes the running line audibly: the classic wide broken
arpeggio on every static chord (e.g. [69,60,57,64,60], a 12-semitone span of
chord-tone skips) becomes a smoother, more conjunct diatonic line
([69,64,60,62,60], a 9-semitone scalar shape). Because the gated heads are
entirely stepwise, the audible effect is "classic arpeggios become scalar
runs." Whether that smoother surface is more "pure Bach" than the arpeggiated
classic is a taste call for the operator's ear. Correctness across both: on
the 1/16 grid, chord tones on strong beats, one PAC, spans tile, suspensions
intact, no register crashes.

CHAZ (architectural only):
The prelude's front-door recipe is now DATA behind a falsifiable loader; the
grand form is byte-identical to the retired constants (the migration's proof).
That data file is the variety seam -- the evolved form is a different piece
with zero code change, exactly the S6 intent. The directed climax is an
opt-in parameter on arch_anchor, byte-identical when unset, only-raising by
construction so the (now-tested) arch-monotonicity invariant holds and no
voiced+suspended golden needed re-validation (S10 Q6 settled). The climax is
deliberately scoped to leave the lock at base, so an operator-approved texture
is untouched -- a bounded, reversible change. The magnitude rider rode an
existing seam (ride_slots dispatch); dialogue-forbids-slots stays a
by-construction constraint, not a bug.

DEFERRED (settled designs, not started -- each a substantial staged follow-up;
NOT rushed, per the no-quick-fix law):
- Registry wrapper / FortspinnungModel + modulating HarmonicGrid + PeriodEvent
  ->Note (finding 0124): the single largest item; delivers dynamics/
  humanisation, not predictability-defeat. Design settled (bespoke grid from
  the PlanStep offset stream, NOT plan_harmonic_grid which is per-bar).
- fix A structural bass + multi-bar pedals: highest-value remainder; overlaps
  the per-leg-engine plumbing + the pedal_point engine. PeriodThreads
  per-concern reorg folds in here.
- root(i) per-leg engine + tour variety (+ legality validator): constrained by
  bend-feasibility (only descending_fifths bends on some hops).
- fix C applied-dominant, D cadence flourish, E per-lap variety (finding 0123).
- 1b intensity-arc re-arm and arch WIDENING (amplitude): would make the climax
  less subtle.

runtests.cmd still needs running (operator's call). byte_identity_guard
(driver.compose path) is unaffected -- fortspinnung has zero driver references.
No commit/prune yet: awaiting operator approval (ruling 2026-07-03).

## 2026-07-04 (15:13) — Repetition gate wired into render-to-Downloads (auto pre-audition warning)

Follow-up to the repetition-gate build (operator ruling 2026-07-04: run it
automatically on every render to Downloads).

- tools/repetition_cli.py: added load_midi (mido, lazy-imported) so the gate
  accepts a .mid directly, plus a reusable warn_repetition(path) helper that runs
  the gate and logs a WARNING per looping span. The CLI now takes .note OR .mid.
- tools/prelude_audition.py: every render now goes through a _render(out, data)
  helper that writes the .mid THEN calls warn_repetition(out) -- all four modes
  (full / planner / production / repro) are gated, so a literal loop is surfaced
  before the ear is spent on it.
- tests/repetition_test.py: added check_midi_loader_flags_the_looping_render +
  a tracked full_prelude_suspend_C.mid reject fixture, so the .mid path (the hook)
  is covered end to end. 13 tests pass; lawcheck clean on all touched files.

Verified: gate on full_prelude_suspend_C.mid warns identically to its .note
(voice 1, bars 28-31). A fresh `--mode full --home C` render is clean (the
2026-07-03 wind-down loop is not reproduced by the current default path), which
is correct behaviour, not a miss.

## 2026-07-04 (15:05) — Repetition gate (pre-audition warning) built + calibrated on bach.db

Operator ruling 2026-07-04: the majority of audition rejects are "repetitive
after bar X / between X and Y"; build a test applied before auditions that
displays a WARNING.

DELIVERED (branch s/repetition-gate, not yet merged):
- src/checker/repetition.py -- pure, deterministic core (A005/A008). find_loops:
  per-voice literal (pitch,duration) tandem-repeat detection of UNKNOWN period.
  Flags a voice whose cell of period p (2..256 events) recurs >= 3x across >= 3
  bars, with the cell holding >= 4 distinct pitches AND spanning >= 3/4 bar.
  OR across voices; reports bar X-Y ("after X" = terminal, "between X-Y" =
  interior). A warning-tier diagnostic (D008/D012/D015): reports, never fixes.
- tools/repetition_cli.py -- pre-audition gate over .note file(s)/dir; tolerant
  of both header dialects; exit code = #files warned.
- tests/repetition_test.py -- falsifiable: 4 must-reject fixtures (the operator's
  looping preludes) + must-pass (his non-looping preludes + 19 real Bach
  openings) + synthetic unit pins for every exemption. 12 pass.

DESIGN GROUNDED IN AN EMPIRICAL STUDY (250 real Bach full pieces from bach.db vs
the 18 flagged preludes):
- LITERAL repetition is the only Bach-safe signal. Harmonic / figural monotony
  (per-bar pc-set loop, bass-root loop) does NOT separate -- real Bach scores
  equal or worse; gating it would reject real Bach (cardinal sin). So the gate
  deliberately does not attempt monotony.
- Discriminators tuned on the corpus: distinct>=4 kills pedal/tremolo/bariolage
  (BWV1006 Preludio); cell >= 3/4 bar kills sub-beat chord-sustaining
  arpeggiation (BWV846 / Italian Concerto idiom, and BWV846-style monotony is
  never literal anyway since pitches change under the figure); Fortspinnung is
  immune (transposes -> absolute stream not periodic).
- RESULT: fires on exactly the 4 preludes that loop (bars 28-31), silent on the
  14 that do not; 15/250 (6%) real Bach, every one GENUINE literal repetition
  (Canon BWV1074, Vivaldi-transcription ritornelli, toccata perpetual-motion,
  organ pedal ostinati, English Suite recurring subject) -- forms absent from a
  2-voice generated prelude.

KNOWN LIMITS (increment 1): (1) a deliberately-repeating ground (chaconne /
passacaglia) will warn -- a literal-repeat gate cannot tell intended ground from
rut; the operator judges by ear. (2) Figural / harmonic monotony (the 14 plain
preludes, if he hears them as dull) is NOT caught -- a separate, harder problem
with no Bach-safe measure found.

NOT wired into check_piece (50 call sites assert on faults; warning kept
standalone per "a test applied before auditions"). runtests.cmd PENDING.

