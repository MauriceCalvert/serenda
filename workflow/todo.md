# TODO

Loose work items without a single repro. A concrete defect goes to
`workflow/findings/` only when it is a separate problem worth its own session
(`way_of_working.md` § *When you find an issue*); a bug in the work at hand is
fixed at the next clean state instead. Run `todo.cmd` at the repo root for the
queue.

**Project-wide inventory (2026-09-14):** `survey_2026-09-14_uncompleted_work.md` holds 116
catalogued items -- 104 adversarially verified, 12 unverified leads -- grouped by kind
(unreachable code, doc-status drift, dead knobs, test gaps, open ear gates). It is a
one-off survey to triage FROM, not a queue: nothing in it is a finding, and it is not
maintained. Re-run the sweep rather than trusting it once the tree has moved on.

## VM-adjacent design work kept from the Tier3 cull (2026-08-13)

Three `docs/Tier3_Design/` docs kept as LIVE work when the folder was culled (the rest
archived). Each is valid and bears on the VM/realizer direction.

- **Cadence redesign — UNBUILT, corpus-grounded** (`docs/Tier3_Design/cadence_redesign.md`).
  The live engine closes every piece on a class PAC: **0 % Picardy** (corpus: 55 % of
  thirded-minor finals that sound a third raise it), one 2-voice final shape (corpus:
  octave 60 % / tenth 30 %), the commonest `1‑7‑1` soprano close absent, and D017-violating
  heavy interior cadences. The cadence engine is a **shared owner engine of the VM**, so this
  fixes every VM close. Verified unbuilt (no `final_family.yaml` / `cadence_grammar.py`; the
  `policy.yaml` + `cadence_policy*.py` engine is still in place). Provenance is `bach.db` —
  re-verify the numbers on `canonical.db` before building.
- **Surface algebra — generalise the realizer to all genres** (`docs/Tier3_Design/surface_algebra.md`).
  `src/surface/` exists; the design makes `render_body` ONE recipe-driven dispatch over shared
  primitives (rhythm / deployment / accompaniment / voicing / register) — the same strangler-fig
  the VM migration runs, and the home for the primitive-authoring discipline (construction
  contract + isolation harness) that answers the tractability lesson. Fold genres onto
  `render_surface` one at a time, ear-gated.
  **TRIGGER — the DANCE family (operator ruling 2026-09-14): unshelving the dances must
  resuscitate the surface algebra in the same breath.** The dance family is `render_surface`'s
  natural and only remaining user — the melody-led genres that exercised it were excised under
  D3, so no shipping genre declares a `surface:` block and the design's §8 "minutes" acceptance
  test is unproven on a live genre. `src/surface/` (18 modules, ~1400 lines) is BUILT, wired and
  dormant behind the opt-in at [`periodic.py:322`](../src/composition_model/periodic.py), so
  resuscitation is a `surface:` block on ONE dance plus an audition — not a build. The failure
  to avoid: unshelving the dances onto a bespoke `render_gait` path and leaving the algebra
  dormant a second time, which is how it got here.
- **Arioso prelude — a melody-led capability the VM lacks** (`docs/Tier3_Design/arioso_prelude.md`).
  Built (`src/surface/arioso_*.py`, `src/common/domain_arioso.py` — corrected 2026-09-14; the
  old `figuration/` path was deleted by the VM migration) but a **melody-led** cantabile texture
  (singing top + pulsing triad) the figuration/broken-chord VM does not cover. Its primitives
  (`cantabile`, `voice_led_cantabile`, `pulsing_triad`, `voice_led_veto`) are surface_algebra's
  first extraction targets — the reference for what the VM must absorb when arioso migrates.

## Harmonic grammar campaign — SUPERSEDED for direction (VM ruling 2026-08-07)

The campaign's build DIRECTION is retired: the VM/realizer is the destination
(CLAUDE.md → `planner_authority.md`). `docs/Tier3_Design/harmonic_grammar_campaign.md`
is kept as the measurement LOG, not a live plan. The diagnosis stands — the engine uses
the circle of fifths as the harmonic FABRIC where Bach uses it as punctuation (root-motion
fifths 0.326 vs engine 0.657; mean circle-chain 1.22 barlines / longest 6 vs engine 10.71,
campaign §5.11/§5.22). Its corollary stands too: the figure is seated at the chord root, so
register is downstream of root motion — which is why three sessions of figuration-layer
register work went nowhere. The ear-approved circle devices (minuet @9b97c8c, fortspinnung
circle @828de47) stay; the circle being the DEFAULT everywhere is the defect.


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


## Canonical corpus + analysis engine — BUILT; consumer repoint + artefact regen remain

`canonical.db` is built and certifies GREEN (spec `docs/Tier3_Design/canonical_corpus_spec.md`,
population phases 1–2/4–6 `docs/Tier3_Design/canonical_corpus_population.md`). The analysis
engine runs against it as canonical pipeline phases (`tools/analyse.cmd`, 8 phases + `--coverage`;
Tier-2 interpret is phase 9), and the mined device-schedule artefacts now carry canonical
provenance. Phase 3 voice separation is EXCISED, not queued (spec §4a: entry condition is a
measurement showing lines beat streams for a named axis).

Open, in order:

1. **The 229 unsegmented combined sources** — loaded and reported, never windowed on a guess:
   markers segment only 48 movements, and 13 of the 94 combined files (9 WTC-II P&F) carry
   neither marker nor silence gap. All 94 have split siblings, so no movement is missing;
   revisit only when a movement exists ONLY inside such a file.
2. **The 108 unidentified sources** — 50 BWV-Anh, 42 unnumbered, 7 Wq/H, 8 whose BWV has no
   catalogue *work* row (541/545/706/897), 1 range-only. Fixable by operator alias rows, not
   by inference.
3. **Regenerate the remaining frozen artefacts** (#0201 steps 1+4, #0204) with corpus-provenance
   stamps; `.note`/gesture regeneration last (`build_samples.py` / `build_mini.py` still carry
   legacy SQL and repoint as part of this).
4. **The §13 consumer repoint.** The provenance stamp + re-founded membership gate are built
   (`analysis/io/provenance.py`, `analysis/io/membership.py`); `analysis/io/corpus_reader.py` +
   `worksets.py` still join the legacy `vPiece`, which `canonical.db` does not expose (§12). Still
   open, in order: (a) reader dispatch in `run.py`, `features.py`, `form_digest.py`,
   `gesture_regions.py`, `build_samples.py`, `build_mini.py` — two lines each, since
   `canonical_reader` already returns the harness's own `Piece`/`Row` types; (b) the canonical path
   in `worksets.py`, where the dedup tiebreak becomes obsolete (`tEncoding.is_canonical = 1` already
   picks one encoding per movement by the §6 quality vector); (c) re-derive the two explicit-id Bach
   worksets (`bach_prelude`, `bach_concerto`) as BWV lists off `catalog`/`catalog_number` — their raw
   ids are dead, whereas the two regex worksets (`bach_invention`, `wtc_prelude`) re-resolve unchanged;
   (d) stamp the regenerated artefacts. **Two operator decisions block parts** — whether *"decoration
   comes later"* was meant to cover `features.py` + `form_digest`, and whether the inert
   `analysis/decoration/` + `analysis/interpret/` stack is revived over canonical or deleted.

## Canon needs a subject stricter than stretto (operator note 2026-08-28, from #0340)

**Re-based again 2026-09-05 by the breathing build** (`canon_breathing_solution.md` §6). "Are some
subjects impossible for a canon?" is now answered and the engine treats it as a fact to REFUSE on,
never to bend around (L021): `canon_admit.refusal` tests the subject against its own image at the
draw, and where the images do not overlap (a 2-bar subject at a 2-bar lag) the burden moves to the
CONTINUATION — the solver returns `None` within its node budget and the draw takes the next subject,
up to 40 times, then refuses naming the fix. What makes a subject hard is dense unbroken sixteenths
(many verticals, few gate-clean continuations); what makes one easy is long values and rests. The
engine genres now COMPOSE their subject with both, so a refusal after this is a surprise to analyse,
not a budget to raise.

`compose --genre canon` is a supported target only for its **dux/comes invariant**, not whole-piece
counterpoint cleanliness (operator ruling 2026-08-28). Now that the S13.7 crash is fixed (#0340),
canon composes end to end but carries hard realization faults (`voice_unison`, `parallel_perfect` --
a #0325-class unison collapse in `canon_line`, independent of the register plan). Root cause per the
operator: a strict canon needs a **subject stricter than a stretto subject** -- the lock
`comes(t) == dux(t - distance) + interval` makes the line answer ITSELF at the whole-ground offset,
a harder self-consonance constraint than stretto. Fixing whole-piece canon cleanliness is therefore
**subject_generator work, deferred**. Until then `tests/canon_invariant_test.py::
check_composed_canon_is_strict_and_clean` is knowingly RED (operator directed no test change); the
dux/comes invariant checks stay green. No finding (canon is not a full-piece publish target).

**Re-based 2026-09-02 by the canon-engine audit** (`docs/Tier3_Design/canon_engine.md` §1): the
`voice_unison` faults are the *band* (an inclusive 12-semitone band seated on the tonic puts the tonic
on both edges, so the dux at the floor meets the comes derived from an earlier ceiling note -- CI-5),
and the seed-13 `parallel_perfect` is the hard-coded 2-bar coda template (CI-7). Neither is a subject
defect, so this is not subject_generator work. The general engine design (`canon_engine.md`
§3-§11, spec `docs/Tier4_Specs/canon_engine_specs.md`) removes both; the RED test stays red until
that engine's Stage 2 turns it green by design (ruling R-2 requested there).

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

Built to rung 4 of `docs/Tier4_Specs/notation_output.md`: `src/output/` (spelling letter
layer, beat-revealing tie/rest splitting, the A0–A5 staff-layout resolver with `check_layout`
REJECT battery, MusicXML 4.0 + direct LilyPond backends), opt-in `compose.py --notation`, corpus
paths byte-untouched by default; LilyPond 2.24.4 compile + MuseScore 3 PDF export both pass on the
four in-scope genres. Remaining named deferrals live in the spec's §§12/14: reference-image diff
battery, contracted-engraver sign-off, constant calibration by eye, phrase/cadence lyric lines.

## Spun peer floor constants — re-derive now that #0278 is fixed (ear-gated, 2026-08-14)

`#0278` replaced the illegal `_first_parallel_free` fallback with a hard-stop and widened the peer
candidate band, so the emptying-set the two floor constants worked around can no longer happen.
Their own comments mandate re-derivation once that precondition holds: `spun_peer._PEER_CURRENCY_RATIO`
(currently `1`, → likely `2`) and the seven-bar `_PEER_SHAPE_CYCLE` (→ a busier schedule). This is an
**ear-gated texture change** — it doubles peer sustain and moves the `equal`-bar share, so it needs its
own audition (compose a before/after on a spun genre and rule by ear). Only after this does #0278's fix
become audible; the fix itself is byte-identical.

## Harmonic phrasing trade — the step-3b proportion the ear owns (from #0265, 2026-08-14)

Campaign §5.1 step-3b: adding phrasing to the root-motion grammar pushed emitted **fifth motion
back up to 0.295** (from 0.166) and **halved thirds** (0.253 → 0.166) — a documented TRADE
"stated so the operator can rule on it". Not a defect (both #0265's fabric cure and the trade
compose cleanly); it is a proportion the ear must judge. Audition a with/without-phrasing pair and
rule on the fifth-vs-third balance before any default moves. Distinct from #0297 (the refused
transition MODEL) — this is a proportion question, that is a model-correctness one.

## 3/2 beam-unit rows — deferred from #0286 (2026-08-14)

`#0286` fixed the live bare-`KeyError` (rhythm_split via `2bdf6e66`; `beam_units.level_step`
now guards with a named A003 assert like its sibling `primary_span`). What is DEFERRED is
making 3/2 a fully-supported **beamed** metre: add `(3, 2)` to `beam_units._PRIMARY_STARTS`
(`(0, 1/2, 1)` — three minim beats) and `_SECONDARY_STEP` (`1/2`), plus the `notation_output.md`
S3.6 beam-units table row. Not done now because no live 3/2 genre emits beamed eighths (the
`hornpipe` idiom is `chordal`/`harmonic_rhythm: bar`, so the beam path is never reached — 7 seeds
engrave with zero beams), making the rows speculative and unverifiable end-to-end. **Trigger:** a
3/2 genre that produces adjacent beamable eighths; then add the rows + doc and confirm-compose.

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

## Vocabulary: generate a lookup surface, and make the generator the checker

**Operator suggestion 2026-08-07**, after asking what `currency` means and finding it defined
nowhere: *"vocabulary is a wall of prose. if someone wants to know what we mean by currency, hard
to find."*

**The measurement that produced it.** Audited 26 terms in live use against all six Tier-1 docs and
the composer's guide. **Five are defined**: `occasion`, `form`, `idiom`, `axis`, `imitation`.
**Fourteen are mentioned but never pinned**: `device`, `rule`, `quality`, `ISA`, `broken_chord`,
`passing tone`, `follower`, `window`, `role`, `periodic`, `canon`, `imitative`, `spun`, `seam`.
**Seven have no normative existence at all**: `currency`, `VM`, `ladder`, `runner`, `leader`,
`holder`, `substrate` — which is precisely the vocabulary the VM is written in. `vm_implementation`
T7 is titled "join the two halves" and its entire content is *runner* and *holder*; neither word
exists in the canonical dictionary.

The words have also multiplied. For the voice carrying the figure: `carrier` (54 modules),
`lead_voice` (44), `leader` (42), `lead_role` (26), `runner` (18), `fig_voice` (17), `dux` (14).
For the other voice: `follower` (69), `comes` (64), `drone` (41), `support` (34), `companion` (20),
`peer` (16), `walk_voice` (14). Some are genuinely distinct — `dux`/`comes` are strict-canon terms,
and `drone`/`support`/`peer`/`walk` are *kinds* of companion — **but with nothing defined there is
no way to tell a distinction from drift**, which is the whole defect.

### What NOT to do, and why

- **Do not convert `vocabulary.md` to HTML.** It is Tier-1 normative and wins terminology disputes,
  so "what changed about this definition, and when" needs clean git diffs. All six Tier-1 docs are
  markdown, and it is read on nearly every session — 158 lines of markdown is cheap.
- **Do not hand-write a second `vocabulary_index.html`.** Two sources for the same words is L017,
  and every term edit would need two edits with the second forgotten. That is a doc-drift generator.
- **Do not split into one file per term.** Every section of `vocabulary.md` is a *contrast set*, not
  a list of entries — *compass · ambitus · tessitura · register* is defined by its own distinctions,
  and *material · figure · transform* by "two and only two". Splitting cuts along the axis where the
  meaning lives, and each file would restate its siblings (L017 again). Per-term **anchors** give
  the addressability the split was wanted for, without the loss.

### The build

1. **Keep `vocabulary.md` as the single normative source.** Add per-term explicit anchors
   (`<a id="term-currency"></a>` — heading slugs are unusable here: terms are not headings, and the
   current headings slugify to `#6--pitch-span-...`, embedding a section number that breaks on
   renumbering).
2. **Add the missing terms**, chiefly a new section for the realisation vocabulary — the VM's own
   nouns are a coherent set and fit the file's existing shape.
3. **Generate `vocabulary.html`** — an A-Z index over per-term anchors. Model on
   `tools/composition_guide/build.py`, which is the house precedent: it assembles the guide, links
   glossary terms to `music4dummies/*.html`, and already reports missing slugs. Stamp the output
   GENERATED or gitignore it, so nobody edits the artefact.
4. **Make the generator the CHECKER (E007).** Have it scan `src/` and the design docs for terms in
   use and report those with no definition — the automated form of the audit above, which found 21
   gaps by hand. It ships already rejecting something, which is the point of a falsifiable checker.

### Three rulings needed before the definitions can be written

Each implies renames across 50+ modules, so they are the operator's, not a drafting choice:

- Are `runner` / `leader` / `carrier` / `lead_role` one concept or several?
- Are `holder` / `companion` / `follower` one concept, with `drone`/`support`/`peer`/`walk` as its
  values?
- Does `spun` name a technique, a figure family, or an engine? It is currently all three.

**Sequencing.** Not filed as a finding — no repro, and it is an improvement rather than a defect.
Cheap to defer, and it gets *easier* after `vm_implementation` T7 joins the runner and companion
tables, because the roles become one thing in the code instead of two. Best taken immediately after
T1, while the terminology is fresh and before the VM work coins more undefined words.

## L002: the full-MIDI-range `(0, 127)` sentinel is inlined in three subsystems (from #0336)

The "whole MIDI range = unbounded/no-constraint" tuple `(0, 127)` is inlined un-named in three
files across three subsystems:

- `src/planner/register_driver_step.py:88` -- `[(0, 127)] * total_bars`, the walk-window
  "whole compass, never read by the spun seat" sentinel;
- `src/counterpoint/certify.py:53` -- `_UNBOUNDED_RANGE = {0: (0, 127), 1: (0, 127)}`;
- `src/subject_generator/subject_dcp_statement_gate.py:31` -- the same `_UNBOUNDED_RANGE`.

Promote one shared constant `FULL_MIDI_RANGE: tuple[int, int] = (0, MIDI_DATA_MAX)` beside
`MIDI_DATA_MAX` in `src/common/constants_piece.py`, re-export it through `common.constants`, and
rewire all three sites (pure rename, identical values -- run the certify + subject_dcp + register
tests to confirm). Split off from #0336 (whose module is `register_script_costs`): the fix is a
cross-subsystem constant promotion that touches counterpoint certification, beyond that finding's
natural reach. The two in-module #0336 L002 riders (`_STEPS_PER_OCTAVE` -> `DIATONIC_DEGREE_COUNT`,
`ORNAMENT_HEADROOM_ST` emission-site rewire) landed with #0336.

## Register ladder rungs re-draw the WHOLE chain, not the offending field (from #0342, 2026-08-28)

`apply_ladder` (`src/planner/register_ladder.py`) does `del violations` and every rung transforms
the ENTIRE span chain regardless of what actually violated; spec S4.4b B.5 says a rung should
"re-draw the offending field". Coarse but functional (the ladder still converges), so a deliberate
re-SCOPE, not a one-line fix -- it needs the `violations` argument (already threaded, currently
dropped) to be USED to target the failing seam/span before a rung transforms it. Split from #0342
(whose other riders landed); no repro (nothing mis-composes today), so a todo, not a finding.
Take it with the S5.4 per-voice register rework, since a targeted rung wants the per-voice plan.
