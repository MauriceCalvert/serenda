# TODO

Loose work items without a single repro. A concrete defect goes to
`workflow/findings/` only when it is a separate problem worth its own session
(`way_of_working.md` § *When you find an issue*); a bug in the work at hand is
fixed at the next clean state instead. Run `todo.cmd` at the repo root for the
queue.

## Harmonic grammar campaign — the fifths fabric (operator ruling 2026-08-02)

**Plan:** `docs/Tier3_Design/harmonic_grammar_campaign.md`. Launched when the analysis
pipeline and a fresh `canonical.db` are ready — the operator's ruling is that we do not have
enough information to fix this yet, and the three corpus layers it needs are the three
weakest ones.

**The measurement that produced it.** Bar-to-bar root motion, 49 WTC preludes against a
36-piece engine sweep: Bach steps 0.351 / thirds 0.256 / fifths 0.187; ours 0.059 / 0.065 /
0.657. Consecutive circle-of-fifths chains: Bach's mean run 1.39 bars and his longest
anywhere is 5; our `prelude_fortspinnung` mean run is **10.71**, with 85% of its barlines
inside a chain of four or more. **Our average chain is twice Bach's longest.** Bach uses the
circle as punctuation (1.43x more likely at a cadence); we use it as the fabric.

> **Every Bach figure in that paragraph was measured on the retired chord column and all of them
> have been re-derived since — steps 0.273 / thirds 0.195 / fifths 0.326 (campaign §5.11), mean
> chain 1.22 barlines with the longest anywhere 6 (§5.22), and the cadence-punctuation clause
> WITHDRAWN on confirmation. The engine's own numbers here are the loose `5 or 6 semitone`
> predicate and have not been re-taken. The diagnosis survives all of it; the arithmetic does not.**

**Why it matters beyond harmony.** The figure is seated at the chord root, so the per-bar
register move IS the root motion folded into an octave. That is why three sessions of
register work at the figuration layer went nowhere: the register is downstream. Fix the root
motion and the register follows for free — which is the campaign's own falsification test.

**Not blocked for everything.** #0264 (the two hands' octaves chosen independently) needs no
corpus, and the circle-chain-context analysis (A5) runs on `root_pc` today.

**Ear-approved and not to be broken without a ruling:** the circle-of-fifths minuet
(@9b97c8c) and the fortspinnung circle (@828de47). The circle is a legitimate device; its
being the DEFAULT everywhere is the defect.


## Kern-derived key + metre lookup for the corpus (operator ruling 2026-07-31)

`bach_catalogue.yaml` is **canonical for key and metre** (ENT E13). It cannot serve that
role yet, so E13 ships an interim -- catalogue where it speaks, MIDI elsewhere, with
`tMovement.metre_authority` recording which. This job is what makes the rule true.

**What is missing.** `time_sig` is on 33.2% of work records and 49.4% of movement records;
only 190 movement records join a corpus movement at all, and just **24 of those carry a
`time_sig` -- 2% of the 1226 canonical movements**. Worse, the values are *aggregates*, as
the catalogue's own header says ("aggregated over every digitised movement of the BWV"):
29 of 38 distinct work-level `time_sig` strings hold more than one metre (`3/4; 4/4`,
`12/8; 4/4`), and so do 40 of 216 at movement level. `score_keys` is worse -- 83 of 216.

**What is wanted.** Movement-level, SINGLE-VALUED `key` and `time_sig` on the catalogue's
movement records, sourced from Humdrum kern editions. Work-level `time_sig`/`score_keys`
stay as summaries and get marked as such so nobody reads one as a movement's metre.

**Scope honestly.** The kern collections the catalogue already cites -- chorales-370,
chorales-185, wtc, inventions, brandenburg, art-of-the-fugue, musical-offering -- cover
**166 of 1226 movements (14%)**: WTC 97, inventions 30, Brandenburg 17, Art of Fugue 11,
Musical Offering 6, chorales 5. They include **no suite, partita, lute or organ work** --
i.e. none of English/French suites (86 movements), other keyboard suites (100), partitas
(40), lute (22), organ (183). Mining what is already cited takes coverage from 2% to 14%
and stops. Reaching the suites needs sources beyond those, and finding them is part of the
job, not a detail of it.

**Order.** Establish the source before writing any parser: what kern exists for the suites
and organ works, under what licence, and whether its movement segmentation agrees with
`tMovement`. A parser written before that question is answered will be rewritten.

**Blocked by nothing**; independent of the ENT rebuild, which is why it is a separate job.
The interim stands until this lands, so nothing waits on it.


## Canonical corpus — the two-design collision is RESOLVED (2026-07-28)

Two sessions designed phases 1–6 in parallel and neither saw the other. Resolved the
same day, in this order: the implementation landed (@fe16311), the operator's D1–D11
rulings were executed on top of it (@3f2e7b2), and the design-only
`canonical_population_design.md` was **superseded and archived** to `docs/archive/`.

The live pair is `docs/Tier3_Design/canonical_corpus_spec.md` (schema, loader,
invariants, execution order) and `docs/Tier3_Design/canonical_corpus_population.md`
(phases 1–6). Each carries an ownership table naming the single owner of every shared
topic; a topic with two homes is doc drift. **D1–D11 live in the population design's
§7a**, each with what it binds in the built pipeline — including the one deviation the
operator accepted (D10: durations are written and flagged, not withheld) and the one
question §8a leaves open for the operator (whether a pin may name a junk encoding).

## Canonical corpus — BUILT 2026-07-28; the artefact regeneration remains (phase 3 EXCISED 2026-07-29)

Spec: **`docs/Tier3_Design/canonical_corpus_spec.md`**. Population design for phases
1–2 and 4–6: **`docs/Tier3_Design/canonical_corpus_population.md`**. The predecessor projects
are CLOSED, not pending: the requantisation project completed 2026-07-27 (all six
steps, @7e49f8e) and was retired the next day together with the cleaning fork's derived
corpus and its whole pipeline (d8fe888); `requantisation_spec.md` is deleted — do not
look for it.
Its two survivals live on: the duration-from-IOI method (now the quantise pass) and
the WAL/backup-API lesson.

**State: phases 0–2 and 4–7 are BUILT and the corpus exists.** Code in
`src/corpus/tools/canonical/` (+ `midi_load/`), driver `tools\corpus\build_canonical.cmd`,
119 tests in `tests/corpus/canonical_*`. `corpus/canonical.db` holds 1,884
sources / 34,098 tracks / 3,873,493 notes / 247,189 events / 1,342 works / 1,204
movements / 1,597 encodings / 1,197 canonical, and **certify is GREEN (0
violations)** — including invariant 1, the per-message no-silent-loss gate the old
loader failed on every count. 8 sources are declared unreadable in
`source_exclusions.yaml` (5 data-byte-out-of-range, 3 malformed key_signature); they
were absent from `bach.db` too, so nothing regressed.

Remaining, in order:

1. ~~**Phase 3 voice separation**~~ — **EXCISED 2026-07-29, not queued.** It was
   de-prioritised on 2026-07-28 after being built, run corpus-wide and written off
   (finding 0209: `most_voices` decided 0 of 1,226 selections; gait, contour,
   archetype-bias, surface-rhythm and imitation all measure BETTER on unseparated
   `(track, channel)` streams than on separated lines). The operator then removed the
   whole surface — `tVoice`, `tNote.voice`, `tEncoding.voices`, `voice_stamp`, phase 3
   — because a defined-but-empty table still invites filtering on "proper lines", the
   move that made every measurement worse. Spec §4a carries the reasoning and the
   entry condition: **a measurement showing lines beat streams for a named axis**. Not
   a queue slot, not "the spec lists it as open" — that sentence is gone too. Kept
   here, struck, so its absence reads as a decision rather than an oversight.
2. **The 229 unsegmented combined sources** — loaded and reported, never windowed on
   a guess: markers segment only 48 movements, and 13 of the 94 combined files (9
   WTC-II P&F) carry neither marker nor silence gap. All 94 have split siblings, so no
   movement is missing; revisit only when a movement exists ONLY inside such a file.
3. **The 108 unidentified sources** — 50 BWV-Anh, 42 unnumbered, 7 Wq/H, 8 whose BWV
   has no catalogue *work* row (541/545/706/897), 1 range-only. Fixable by operator
   alias rows, not by inference.
4. Regenerate the frozen artefacts (#0201 steps 1+4, #0204) with corpus-provenance
   stamps; `.note`/gesture regeneration last. **This is now the ONLY thing between the engine
   and a fully live analysis chain** — the decoration and interpretation stacks landed
   2026-07-30 as canonical phases 8 and 9 (next section), and `tools/analyse.cmd --coverage`
   measures exactly which modules still wait on it: the grammar-mining and figure-mining legs,
   deterministic and ready but blocked because mining would OVERWRITE a frozen artefact the
   composer currently runs on. That overwrite is an operator-gated step, not a wiring one.

## Analysis engine — RESUSCITATED end to end (2026-07-30)

The whole Tier-1/Tier-2 stack now runs against `canonical.db`, as canonical pipeline PHASES rather
than a sidecar (A009: `analysis -> corpus`, never the reverse), and there is at last one command
that runs the engine:

- **Phase 8 decorate** + **invariant 13** (9 tables, 27 reject fixtures), and **phase 9 interpret**
  — `src/corpus/tools/canonical/interpret_*.py`, 9 Tier-2 tables (`tMovementClass`, not
  `tPieceClass`: `piece` is a poisoned name) + **invariant 14** with its own reject battery. Both
  wired into `build_canonical.cmd` BEFORE certify, both separately invocable and idempotent.
  `src/analysis/{decoration,interpret}/` are DELETED — 31 modules became 24, and nothing else
  imported them.
- **Certified GREEN on the real corpus** over a backup-API clone: 259 columns declared (98 core,
  70 decoration, 91 Tier-2), 0 violations, across 2.1M decorated notes and 4.2M Tier-2 rows.
- **`tools/analyse.cmd`** — 8 phases, fail-fast: corpus identity, catalogue selection, piece
  digests, features, form, DETECT devices, gesture region + grammar, model-leg payload.
  `--coverage` measures `src/analysis/` and prints every file at 0% with a stated reason; the
  UNDECLARED list is empty, and a non-empty one exits non-zero. It earned its keep on the first
  run: `analysis/device/deco_context.py` called the LEGACY reader directly, so the entire device
  leg crashed on canonical.
- Gesture repointed: `vPiece.Tracks` -> `tEncoding.channels` (the actuator count; `tracks` is
  posterity only) and `InferPitch` -> the catalogue key, falling back to the Tier-2 detected area.

Remaining, small: `build_samples.py` / `build_mini.py` still carry legacy SQL. They are the `.note`
sample generators, and their regeneration IS item 4 above, so they repoint as part of it rather
than before it.

The transitional freeze is **not yet lifted, and the reason is now a concrete task
rather than a missing corpus.** `canonical.db` exists and certifies, but no consumer
can read it: the analysis harness (`analysis/io/corpus_reader.py`, `worksets.py`,
`device_bars.py`, `tools/corpus/build_samples_cli.py`) joins the LEGACY schema and the
`vPiece` name, which `canonical.db` deliberately does not expose (§12: the name is
poisoned so a stale reader fails loudly rather than misjoining ids). Spec §13 lists
the rewrite: header/membership readers repoint to `vMovement`, note readers join
`tNote`/`tTrack` inside the canonical encoding's tick window, and the membership gate
is re-founded on a corpus-provenance stamp because piece-id portability dies with the
fork model. **That repoint is the next consumer-facing step (item 4 below).** Until
it lands, `bach.db` stays retired read-only (tool guards + the filesystem attribute)
and the mined artefacts stay frozen. The other composers' DBs are untouched and live.

**Progress 2026-07-30 — the §13 PREREQUISITE has landed.** The provenance stamp and the
re-founded gate are built (`analysis/io/provenance.py`, `analysis/io/membership.py`):
identity is checked before membership, an unstamped artefact is refused against canonical
and allowed against legacy, and `assert_pieces_present` moved out of the legacy reader.
Nothing else may repoint before this, because a stale id is *present* in the new corpus
rather than absent. Still open, in order: (a) reader dispatch in `run.py`, `features.py`,
`form_digest.py`, `gesture_regions.py`, `build_samples.py`, `build_mini.py` — two lines
each, since `canonical_reader` already returns the harness's own `Piece`/`Row` types
(§13 corrected: this is a dispatch, not N rewrites); (b) the canonical path in
`worksets.py`, where the dedup **tiebreak becomes obsolete** rather than repointing —
`tEncoding.is_canonical = 1` already picks one encoding per movement by the §6 quality
vector; (c) re-derive the two explicit-id Bach worksets (`bach_prelude`, `bach_concerto`)
as BWV lists off `catalog`/`catalog_number` — their raw ids are dead, whereas the two
regex worksets (`bach_invention`, `wtc_prelude`) re-resolve unchanged because they match
on `sourceFile`; (d) stamp the regenerated artefacts. **Two operator decisions block
parts of this** — whether *"decoration comes later"* was meant to cover `features.py` +
`form_digest` (§13 listed them under the decoration stack in error), and whether the
inert `analysis/decoration/` + `analysis/interpret/` stack (~2,800 lines, reads the
retired cleaning fork's deleted corpus) is revived over canonical or deleted.

## Shelved (tried hard, failed)

Directions the operator abandoned by ear. Recorded so they are not re-proposed
as ready work; revive only on a fresh, sharper goal.

- **Chromatic idiom** — shelved 2026-07-12 ("tried hard but failed"). The
  chromatic figuration idiom never reached the ear bar: a free chromatic melodic
  line just clashes, and the harmonised descending-chromatic-bass (passus
  duriusculus) was analysed but never landed as a distinct, approved idiom. Kept
  in the taxonomy as a figure family; not pursued.
- **Ricercar** — shelved 2026-07-12 ("tried hard but failed"). See findings
  #0159 / #0160 (both wontfix): the episode rep-seam reseat shipped, but the
  deeper voice-0 register bug and the genre as a whole are off the publish path.

## Lab UI improvements (operator notes, 2026-06-24)

Merged from the operator's `lab_improvements` scratch. Scope: `tools/lab`
(`manifest.yaml`, `static/index.html`, `lab_core.py`).

1. Top-bar **pieces | subjects** toggle: when *pieces* is selected, hide all
   subject widgets; when *subjects* is selected, hide all non-subject widgets.
2. Hide any widget that is empty for the current selection (e.g. genre
   chaconne).
3. Tension-curve points show a hand cursor on rollover but cannot be changed —
   make them draggable/editable.
4. The message window under the piano roll must be vertically resizeable
   together with the piano roll.
5. Countersubject widget: the strong-beat-dissonance control still defaults to
   0 — that was an acceptance-testing affordance, intended to be hardwired
   afterwards. See **#0092** (Bob ruled the SBD penalty should come off 0;
   restoration is output-changing and operator-auditioned).

## subject_generator parameter rework (operator notes, 2026-06-24)

Merged from the operator's `subject_generator_rework` scratch. These are
musical parameter-tuning intentions — they change output, so they are
**ear-gated (not byte-identity-gated)** and distinct from the structural
decomposition tracked in `docs/Tier3_Design/subject_generator_decomposition.md`.
Audition before any default moves.

- **kopfmotiv (km):** gesture pool = 0.5; min leaps = 1; min pool = 10;
  top-k = 5; quality-min = 0.9; leap floor = 4. Unify the per-genre span
  (fugue 5 / invention 9) into a single **span 5–12**. Remove `tonic_max`
  (the tonic-saturation cap).
- **subject line:** the ascending-bonus range 0..50 should **center at 25**;
  **delete** figure-regularity.

## Parked Rameau clavecin form (gated on imitative-model development, 2026-07-11)

The `rameau_clavecin` analysis (`docs/Tier3_Design/rameau_clavecin_analysis`) found
four textural poles; two are built and live (`rameau_moto` = figuration/carrier-swap,
`rameau_musette` = pastoral drone). The homophonic pole (La Gracieuse — an RH tune
doubled in parallel sixths over a tonic pedal) needed a third voice and is off the
table under the strict-2-voice rule (operator 2026-07-17). The imitative pole remains
parked on capability:

- **L'Écho (rigaudon, imitative pole) — gated on IMITATIVE-MODEL development, not
  voices.** Built then parked by ear (memory `rameau-rigaudon-parked-imitative-spins`;
  `invention` re-key, octave answer, Em): the ImitativeModel SPINS — ~3 subject
  entries in 35 bars, long episodes looping one neighbour cell, static-reading rhythm
  (the "engine spins, Bach travels" wall). Re-attempt a standalone imitative Rameau
  dance only after the imitative episodes RE-ENTER / DEVELOP the subject in the tour
  keys instead of looping (the same block that parked imitative/CS genres). Note: the
  verbatim octave answer (`answer_interval: 8`) also parallel-octaves the two hands
  where they track — a tonal 5th avoids that.

check_piece should DETECT a crossed minor 2nd (the lower-role voice a
semitone above the upper at a common offset), so composed PIECES are
guarded for it, not just subject generation. #0067 prevents it at the
subject-pair gate (`generate._crossed_minor_seconds`), but the piece
checker still misses it (D010: guards detect, generators prevent). No
current piece repro — file a finding if one surfaces in a composed
episode/entry; until then this is hardening.

#0066 watch item: when the ceiling-aware uncross (`episode_renderer.
_uncrossed_opening_knots`) declines a tessitura-breaching shift and accepts
the soft crossing, the re-pitched joint solve can expose a parallel-perfect
elsewhere on an already-marginal piece. Repro: the `invention`/Freude brief
at seed 18 (`output ... invention_G_18`) gains a parallel at bar ~16 (1 → 2
hard errors) while its range error is removed. Likely a [[0058]]-class
seam parallel surfaced by the register change, not the uncross logic
itself. Promote to a finding (or fold into #0058) if it recurs on a
shipping-corpus piece; the Full/{13,42,3331} corpus is unaffected.

Add Andante's full 28K diminution table to episode_solver.

Audit Andante's 30+ Viterbi cost terms (docs/Tier4_Specs/viterbi_specs.md)
against episode_solver's implemented set; port the terms that matter.
Follows from the 2026-06-10 episode-canon ruling (option A).

In prose for humans, write the project name "sérenda" (front-stressed,
SÉ-ren-da) so it does not read as rhyming with "surrender". Plain
"serenda" is the fallback for URLs, code, file paths, and identifiers
where the accent gets dropped.

## Humanisation layer (ported 2026-06-17; docs/Tier5_Guides/humanisation.md)

Build the validation corpus the design's §"Validation Strategy" calls
for: compare humanised output against transcribed performances (the Bach
samples in docs/Tier6_Reference/andante/viterbi/bachsamples/ are the raw
material). Until then the profiles are unvalidated hand-tuning.

Declarative-rules pass (A001) over the humanisation models — DELIVERED
2026-06-20 (v1.6 Phase A2, narrow scope). The additive boolean-flag
contributions (agogic, voice balance, the flag arms of harmonic tension)
now share one `sum_flag_contributions` applicator over a `FlagContribution`
tuple (`humanisation/analysis.py`). The continuous / non-commutative
formulas (rubato, envelope, motor, contour, metric, the articulation gate
chain) stay as local formulas by operator ruling — forcing them into a
data DSL would worsen the tuning surface. Byte-identical render.

Decide whether to reinstate the stochastic-drift and touch-variation
models as a true render-time RNG draw (fresh seed per render, logged so a
take can be replayed; pinning opt-in). Per the 2026-06-22 operator ruling,
A005 bounds the engraved music, not the performance pass, so live RNG is
legal here -- no planner-seeded replay required. Gated on C2 (add only if
the deterministic layer reads as mechanically regular). Omitted in the port.

## Performer hints are COMPOSED, not engraved (operator ruling 2026-07-03)

The engraved pages read sterile next to a real Bach urtext because the
composed surface carries no performance speech. Operator ruling: "trills are
either written out or absent; if they should be there, it's the planner's
job" — the notation layer stays faithful to the surface (D008) and never
invents signs. The gap is therefore PLANNER work, in taste order:

1. **Ornament plan — FIRST SLICE BUILT (2026-07-03).** `Note.ornament`
   (planner-owned, VALID_ORNAMENTS) + the cadence renderer realises the
   `cadential-trill` tell as a sign on the soprano's penultimate note when
   the drawn template does not write it out — every final PAC now closes
   with its trill, written out or signed. REMAINING: mordents on long
   opening notes (same mechanism, needs a planner rule for WHERE).
2. **Sparse articulation slurs.** Bach autographs slur paired sigh figures
   and some triplet groups — a voice-leading statement, so composed, not
   editorial carpet. Needs a slur field on the surface + planner rules.
3. **Final fermata.** Bach closes nearly every piece with one; the planner
   marks the final chord, the writers engrave the sign.
4. Dynamics: NONE for harpsichord (authentic); revisit only for consort.

The writers already engrave any of these the moment the surface carries
them (S5.7/S8 element contracts are specced and the sign vocabulary is in
place in the spec; per-note fields + planner rules are the missing half).

## Notation output — MusicXML / LilyPond (BUILT 2026-07-03)

Built to rung 4 of `docs/Tier4_Specs/notation_output.md` (which supersedes
the old `musicxml_writer.md` and reactivates #0064's resolver design,
consuming #0065's tempo helpers): `src/output/` — spelling letter layer over
`spell_line`, beat-revealing tie/rest splitting, the A0–A5 staff-layout
resolver with `check_layout` REJECT battery, MusicXML 4.0 backend (one
braced part / two staves / divisions 96 / exact backup arithmetic) and the
direct LilyPond backend (manual beams + stem beam counts, `!`/`?` glyphs,
`\change Staff` cross-staff). Wired into `driver.compose` behind the opt-in
`notation` flag (`compose.py --notation`); corpus paths byte-untouched by
default. Both external oracles pass on all four in-scope genres (LilyPond
2.24.4 compile, MuseScore 3 PDF export). Remaining named deferrals live in
the spec's sections 12/14: reference-image diff battery, contracted-engraver
sign-off, constant calibration by eye, phrase/cadence lyric lines.

## YAML editor commit-path defects (parked 2026-07-05, was finding #0109)

Parked from the findings queue by operator ruling 2026-07-05. The
structure-inferred YAML editor (tools/lab/yaml_editor.py + tools/lab/serve.py
/api/yaml/* routes) is byte-clean on today's corpus, but an adversarial review
found defects on valid YAML scalars the corpus does not yet contain, plus a
Windows scope bypass (rule D010). Deferred, not scheduled. Severity was HIGH.

Root cause of most: a dialect split -- build_model resolves scalars with ruamel
round-trip (YAML 1.2) while the proof gate and the real consumer
(lab_core.load_yaml = yaml.safe_load) use PyYAML (YAML 1.1).

- **A. Silent source corruption** -- _coerce_scalar re-synthesises a plain
  int/float for every surviving scalar, dropping ruamel's Hex/Octal/Binary/
  underscored subtype (0xFF->255, 0o17->15, 1_000_000->1000000) on an unrelated
  structural edit; the proof gate agrees on the wrong bytes and does not abort.
- **B. Spurious abort** -- same split, opposite direction: values PyYAML reads as
  bool/int/float but ruamel reads as string (country: no; ratio: 3:2; exponent
  floats 1e-05) make the gate reject a clean edit with a misleading 500.
- **C. Case-insensitive scope bypass** -- is_editable_rel lower-cases only the
  .yaml suffix test; EXCLUDE_SEGMENTS/PREFIXES stay case-sensitive, so on NTFS
  'Output/secret.yaml' / '.GIT/evil.yaml' resolve into the real excluded trees
  and commit_to_source writes there (reachable over /api/yaml/*).
- **D. .inf/.nan break file load** (read path only; json.dumps emits bare
  Infinity/NaN which the browser's Response.json() rejects).

Canonical fix set: align the model's scalar VALUES to yaml.safe_load (the
consumer) while keeping ruamel's round-trip tree for structure; preserve
representation of unchanged survivors in _coerce_scalar; dot-inject exponent
mantissas + map inf/nan in _fmt_float; casefold the scope predicate (re-derive
the ROOT-relative path from the resolved on-disk Path); assert math.isfinite in
to_widget_model. Each fix ships a falsifiable rejecting fixture. Full write-up
was finding #0109 (recover from git history if reactivated).

## Analysis harness build (docs/Tier3_Design/analysis_harness.md, opened 2026-07-10)

The A-E harness + `banalyser` skill (operator: "build it", S10 ratified 2026-07-10:
`analysis/` package home; `src/grammar/` engine built now, proven by re-homing
ritornello; one superset feature table with work-set-declared voice roles). **A-D + banalyser DONE & integrated @507b2d2** (state + resume pointer in memory
`analysis-harness-build-state`). Phase E (`src/ritornello` -> `src/grammar` re-home of
ritornello; byte-identical E1 then generalise E2) is the only remainder -- the full
map-derived plan, the two RNG salts (1054 / 10541) + draw order, the 4/4 metre asserts,
the bridge, and the byte-equivalence baseline (bwv1054 seeds 13/3331) live in
**analysis_harness.md §13**.

- **DRY debt (Phase A).** `analysis/corpus_reader.py` duplicates the note/meta SQL of
  `tools/corpus/build_samples_cli.py` (`_load_notes`/`_load_meta`) -- the `.note` read
  convention. Converge both onto ONE reader that lives in `src/corpus/` (so `src/corpus/`
  -> it and `analysis/` -> `src/corpus/` -> it both hold, respecting A009), once the
  harness is proven. Until then the two MUST NOT diverge the ORDER BY
  `(rawOffset, -midiNote, rawDuration)` or the values (quantised Offset/Duration).

## WTC prelude thread — parked 2026-07-11 (operator "hold, file as todo")

Most of the original `s/gesture-stream-wtc` pile has since landed independently
(the `literal_repeat` HARD checker, the checker spacing-ceiling removal, the
`wtc_prelude`/`prelude_arch` phase-bank grammar) or been junked (the gesture_stream
COMPOSER — DONE 2026-07-12 on `s/rm-gesture-stream`, keeping the ruler + grammar
mining; findings #118/#157 wontfix). The half-built 3-voice held-inner arpeggio fill
is off the table under the strict-2-voice rule (operator 2026-07-17). The one live
remainder is the voice-layout refactor:

- **Voice-layout full-unify (finding #0156; design in
  docs/Tier3_Design/voice_layout_unify.md).** Canonical `common/voice_layout.py`
  (VoiceLayout) + `SpanRoles` + one `inner_fill_core`; 19-step migration, mostly
  byte-identical. Operator chose FULL scope (all modules: figuration/periodic/episode/
  cadence/fortspinnung/scoring). Step 6 (the checker fix) is the one behavioural change.
  Still valid as voice-role-convention hygiene independent of the (dropped) held-inner.

## Continue the elaboration-rhetoric redesign (2026-07-20) — applied dominants + tail

The perpetual-motion fortspinnung was "terribly predictable" (operator). Three elaboration levers
(docs/Tier5_Guides/elaboration_rhetoric.md) LANDED this session on the device_schedule spun texture,
all cell-preserving, 2-voice, deterministic, over the shared render_spun_span second_voice hook:
  L1 rhythmic developing-variation (figuration/spun_elaboration.bar_rhythm_cell: every 3rd bar the
     figure AUGMENTS to an 8th-note relief bar; gated by FigurationSpec.elaborate);
  L2 textural contrast (data-authored DeviceRecipe.figure_family in base_recipes.yaml: trade->
     spun_dialogue, sequence->spun_parallel [parallel 6ths on the 8th grid], modulate->spun_suspension);
  L3 harmonic enrichment via spun_suspension (held support leans prev pitch into a downbeat dissonance,
     resolves down a step -- a re-struck 4-3/7-6 the dissonance checker credits).
Two parallel investigations are cached in the session's workflow transcripts (textural-contrast +
harmonic-enrichment); their corpus findings are summarised in the workflow/completed/ lever entries.

REMAINING, in priority order:

1. APPLIED DOMINANTS (corpus #1, the biggest missing colour). The corpus is decisive: a perpetual-
   motion 2-voice fortspinnung enriches primarily by APPLIED (secondary) DOMINANTS -- sharpen the
   approach into each descending-fifths target (raised 4th -> leading tone of the next chord, esp. the
   dominant; plus a flat-7 V7-of-IV). The existing plan_harmonic_grid `tonicise_key_seams` /
   _apply_seam_tonicisation machinery does NOT fit: it was built for the GAIT renderer (keys every
   BAR to its slot's local_key) whereas the spun figure keys per-SPAN (spec.from_key); enabling it
   threw a spelling clash ("note sits 5 semitones off"). NEEDED: a spun-texture-aware chromaticisation
   of the descending-fifths SEQUENCE slots -- make each sequence chord an applied dominant of the next
   (raise its third to a major/dominant quality via HarmonicSlot.raised_natural_pcs), threaded so the
   spun figure spins the raised leading tone, the seat (_root_degree_in_frame uses root_pc, unchanged)
   is unaffected, and spell_and_emit + the checker accept the chromatic chord tone. Read: planner/
   harmonic_planner.py (plan_harmonic_grid), planner/harmonic_planner_dominant.py, theory/grid_harmony.py
   (raised_natural_pcs consumption), common/domain_harmony.py (HarmonicSlot). Ground the exact
   chromaticisation in bach.db BWV925/928/860 (the #4 and b7 accidentals). Ear-gated; blast radius =
   figure spinning + speller + checker, so predict-then-one-compose per way_of_working.

2. HELD-SUPPORT DISSONANT-FALLBACK WARNINGS (pre-existing quality item; candidate finding). The held
   support (_ranked_support_positions in figuration_spun_cell) falls back to a DISSONANT chord tone
   (rank 2) when no consonant one fits on its side of the figure -> the checker emits
   unprepared_dissonance WARNINGS (wtc_prelude/spun_gesture has ~2/10 seeds; more via the spun_gesture/
   spun_suspension modulate spans). "Fallback is a sin": widen the support seat or the figure rotation
   so a consonant support always exists, or let the support move off the strong beat -- don't ship the
   dissonant fallback. File a finding with a repro seed.

3. SUSPENSIONS are currently MODEST -- they only fire in the sparse modulate (spun_suspension) spans and
   only when the held tone happens to be dissonant + resolvable. Options: extend spun_suspension to the
   descending-fifths SEQUENCE (the corpus's home for 4-3/7-6 chains) with a genuinely sustaining lower
   voice; or make a real PREPARED chain (each resolution prepares the next). Ear-gated.

4. Finding 0175 (spun figure seam register-leap, class 3) is still OPEN + operator-deferred; it is more
   audible now that --bars makes long pieces routine.

Audition reference: prelude_fortspinnung seed 1007 --bars 30 (C) is the running example; deliver the
full bundle incl .brief per [[audition-presentation-rules-2026-07-15]]. Everything above is on the spun
texture only -- wtc_prelude/prelude_arch is byte-unchanged (gated).

## Register trajectory keyed by ROLE, should be VOICE (operator todo, 2026-08-04)

Campaign §8 #4, the operator's own dichotomy: register continuity is a property of a
VOICE (the right hand goes on sounding where the right hand was); the carrier swap is a
property of a ROLE (the figure is a job that moves between hands). The engine threads one
`prev` chain through the ROLE, so every swap asks the incoming hand to continue from where
the other left off — neither continuity. The obvious pedal fix was built, measured, and
REVERTED (seam 24.50 -> 23.17, noise; spawned a `prelude_solo` physical_leap fault). The
per-voice register chain is corpus-decisive (95.5% paired), moves zero faults, drops the
bass an octave on 19 bars — EAR-GATED, the operator's to judge. §5.5's one surviving
signal (octave re-registration, lift 3.25) argues for it, and the figure voice's missing
physical-leap bound (memory: the 26-semitone leap at C/1003 b22) lands in the same rework.
Deserves its own session.

## Render SOP: full bundles always include the expanded brief and PDF (operator todo, 2026-08-04)

When rendering FULL bundles, always include the expanded brief and the PDF in the bundle.
An SOP change to the publish/render path (`workflow/runbook.md` + the publisher), not a
code defect. Update the runbook and the bundle assembly in the same change.

## M006 is RED on master: two `roundtrip.py` (found 2026-08-05, not filed)

`lawcheck_test.check_m006_holds_across_the_project` fails, and has since **27ee3a82**
(2026-08-02, *"wip: stages 3-5 before the master merge"*), which added both files in one
commit:

    src/analysis/proof/roundtrip.py
    tools/analysis/roundtrip.py

Both are post-cutoff, so neither is grandfathered and M006 ("no two NEW .py files share a
basename, across the entire project") is genuinely broken. Repro:

    python -m pytest workflow/tools/lawcheck/lawcheck_test.py -q

The fix is a rename plus its importers, in the analysis harness — someone else's subsystem
and its call to make, which is why it is recorded rather than repaired in passing. NOT
filed as a finding: the operator's standing ruling is that the queue (270) is not to grow
without a reason. Ask before filing.

**The 2026-08-05 `--new-only` hook change does NOT hide this.** That test calls
`check_m006.check_paths` over the whole project directly, not through the hook, so the
suite keeps failing until the rename lands. What the hook change does affect is a *merge*
that carries both files: the collision is present on the parent, so it no longer blocks the
merge commit — which is the intended behaviour, and this todo is why it stays visible.
