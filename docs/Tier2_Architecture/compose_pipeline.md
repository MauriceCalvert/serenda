# The Compose Pipeline — stage-by-stage orientation map

*An implementation map of the end-to-end compose path, from a YAML
brief to a rendered `.flac`. Unlike `design.md` (which carries the
musical/architectural rationale with no code references), this document
names the owning modules and the key functions, so a reader can jump
from "what happens here" to "where it lives". It is the prose companion
to the interactive pipeline page — `compose_pipeline.html` in this
directory — which renders these stages as a click-through diagram.*

**Snapshot: 2026-06-28.** The stage SEQUENCE, module ownership, and the
A005 boundary are stable architecture. The `file:line` anchors are a
point-in-time convenience and will drift as code moves — re-derive the
call order by reading `compose()` in `src/driver.py`, and re-derive a
function's location with grep before trusting a line number here. If you
change the control flow, update this map in the same commit (doc drift
is a defect).

> **Correction 2026-09-14 — stages 3, 4 and 8 name DELETED modules, not drifted lines.**
> Two excisions landed without sweeping this map. (1) The OLD kopfmotiv/CP-SAT subject
> engine went at `128812bf` (2026-08-19): `src/subject_generator/generate.py` and
> `countersubject.py` no longer exist, so stage 3's whole owner block is orphaned. (2) The
> contrapuntal-function model went at `86f059ca` (2026-06-28 — the same day as this
> snapshot): `src/planner/function_preferences.py`, `function_schedule.py`, the
> `FunctionSchedule` class, the `FUNCTIONS` constants, `data/texture/*.yaml` and the plan's
> `function_schedule` field are all gone. `grep -rn 'def generate_countersubject\|def
> build_function_schedule' src/` returns nothing — these are deletions, not renames, and
> the drift caveat above does not cover them. The stage SEQUENCE and the A005 boundary are
> unaffected; only the ownership pointers in stages 3, 4 and 8 and in the §5 source map.
> Each is corrected in place below with a dated marker, the superseded prose kept as
> written.

---

## 1. The two phases and the `.note` boundary

The pipeline has exactly two phases, split by the engraving of the
`.note` file. This is law **A005** ("RNG in planner, determinism in
executor") made physical, and it is the single most load-bearing fact
about the system.

- **Compose & engrave (stages 1–6) — deterministic per seed.** Every
  musical decision is a pure function of the brief and its `seed`.
  Randomness enters at *only* two stages — subject generation (3) and
  form planning (4) — and is always a salted `random.Random(seed + …)`
  draw consumed inside the planner. The renderers, checker, and scorer
  below the planner read no RNG. Same seed ⇒ byte-identical `.note`.
- **The `.note` file** is written once the piece is fully decided
  (`_write_note`, `src/exordium/exordium_writer.py:1026`, called from
  `src/driver.py` ≈ line 1020). It is the byte-reproducible record of
  every compositional decision — the artifact the byte-identity guard
  protects.
- **Perform & render (stages 7–9) — RNG permitted, score unchanged.**
  Humanisation is the one sanctioned render-time RNG exception (operator
  ruling 2026-06-22): it sits *past* the boundary, so two performances
  of the same piece may differ as a human's would, without ever
  changing the engraved `.note`. (In the current code humanisation is
  still deterministic per intensity — no RNG is instantiated yet; the
  ruling permits it, plan item C3.)

This phase split is the implementation of the two-layer model in
`design.md` §5 (Specification vs Realisation). See also
`Tier1_Normative/laws.md` (A005), `archive/planner_architecture.md` (the
declare-then-fill principle; archived 2026-09-15), and `Tier5_Guides/humanisation.md`.

---

## 2. Compose & engrave (deterministic per seed)

### Stage 1 — Resolve brief  ·  `src/brief`

Loads the genre and affect YAML, overlays the operator brief, validates
every field against closed sets, and freezes a `ResolvedBrief` record
that pins every global specification (seed, home key, mode, metre, voice
count, key path, instrument profile, forces/consort) for all downstream
stages.

- `resolve` — `src/brief/brief_resolver.py:47` — orchestrates load,
  overlay, validation, key resolution, `ResolvedBrief` construction.
- `resolve_journey` — `src/planner/key_journey_resolver.py:40` —
  deterministic map of Roman-numeral labels to concrete keys relative to
  the home key.
- Called from `compose` — `src/driver.py:706`.

**RNG:** the seed is *first consumed* here — `random.Random(seed_variant)`
draws the home key (≈ line 355), exordium recipe (≈ 368), and archetype
(≈ 422); journey labels draw from `seed + SEED_FORM_JOURNEY_SALT`.
Planning only; nothing downstream of the plan re-draws. **Pre-`.note`.**

**Notes:** consort supersedes forces (operator ruling 2026-06-26) — the
consort's planner-facing binding populates forces for the compass clamp
so `.note` stays byte-identical. The chosen `composition_model` gates
which knobs are validated (figuration models skip subject/answer
geometry; `Tier3_Design/genre_pluralism.md` §11). **Corrected 2026-09-15:** that design
doc was retired at `6d27e2b8`, and the `figuration` Form is gone
(`Tier1_Normative/definitions.md` §Form). The live statement is `ModelKnobs`
(`src/composition_model/base.py:52`): the imitative model validates the subject/answer
knobs; the non-imitative models supply inert, schema-valid defaults.

### Stage 2 — Choose Form model  ·  `src/composition_model`

Registry dispatch selects the Form-axis grammar (imitative, periodic,
device_schedule, prelude_arch, canon, canon_engine: `composition_model.MODELS`)
by name. **Corrected 2026-09-15:** this listed the excised `figuration` and
`variation` Forms and a `chordal` model. The chosen strategy owns its
section grammar: it plans entries/episodes (or figuration spans),
validates its invariant subset, and builds the harmonic grid.

- `get_model` — `src/composition_model/__init__.py:29` — registry
  dispatcher; raises on unknown; enforces A001 (no model branching in
  orchestrators).
- `model.build_spans` — invoked from `src/planner/formal_planner.py:163`.
- `ImitativeModel.build_spans` — `src/composition_model/imitative.py:180`.

**RNG:** the surface-content variety stream (`SEED_CONTENT_VARIANT_SALT`,
salted to decorrelate from the form and cadence draws) is passed to the
model as `content_rng`; periodic consumes it, others ignore it. **Pre-`.note`.**

### Stage 3 — Draw subject  ·  `src/subject_source_dcp.py`, `src/counterpoint`

> **Corrected 2026-09-14.** Heading was "Generate subject · `src/subject_generator`
> (CP-SAT)". There is no compose-time CP-SAT subject solve any more. `compose()` calls
> `model.generate_pair` (`src/driver.py:310`; the port is
> `src/composition_model/base.py:143`), `ImitativeModel.generate_pair`
> (`src/composition_model/imitative.py:178`) draws through the injected `SubjectSource`
> seam (`src/subject_source.py:38` — `DEFAULT_SUBJECT_SOURCE = DcpSubjectSource()`), and
> `DcpSubjectSource.generate` (`src/subject_source_dcp.py:130`) takes one of exactly two
> routes:
>
> - **Committed library (the default).** Resolve the brief to a frame directory
>   (`frame_dirname`), read `data/counterpoint/subjects/<frame>/subject_prizes.yaml`,
>   filter that pool by mode, intricacy rung, consort playability (`consort_admits`) and —
>   on the apex-seating weave path — the register arch, pick one by seed, walking forward past a
>   row the piece cannot sound (a MINOR row whose subject never sounds degree 1, heard in the relative
>   major, `_states_its_tonic`; not answer-clean where needed; on a two-line imitative frame
>   with two single-line players, a row whose lines do not SEAT on both players in the home key and
>   its dominant, `exposition_seats`) (`_select_row`,
>   `src/subject_source_dcp_select.py:85`) — or exactly the row a `subject_stem` pins, from the
>   manifest or from the frame's pin-only `pinned_subjects.yaml` (rows a re-sweep dropped that a
>   published or approved piece still pins, `src/subject_source_dcp_pinned.py`) — rebuild the pair losslessly
>   (`pair_from_survivor`, `src/subject_generator/subject_dcp_render.py:45`) and stamp the
>   brief's key. The rows come from an OFFLINE sweep — `tools/dcp/dcp_subject_search.py` then
>   `tools/dcp/dcp_promote_subjects.py` — so the CP-SAT in `src/counterpoint/solve*.py` runs at
>   SWEEP time. Inside `compose()` a subject is read back, never re-solved.
> - **On-demand product A** (`intricacy: solo` with no pinned `subject_stem`; operator
>   ruling 2026-09-03, `Tier3_Design/sg_engaging_subjects_solution.md`). No manifest exists
>   for it. `generate_subject` (`src/subject_source_dcp.py:99`) takes a head class from the
>   archetype's corpus-prior schedule (`src/counterpoint/gesture_class.py:58`) and
>   CONSTRUCTS the subject with `compose_subject`
>   (`src/counterpoint/gesture_compose.py:123`) — construct, do not solve — walking down
>   the schedule until one comes out legal and asserting loudly if none does.
>   `_pair_from_subject` wraps it as a subject-only pair (`cs1_transform='solo'`) for the
>   consumers that read only the subject line, the canon family.
>
> **RNG:** unchanged in kind — still pre-`.note`, still a pure function of `brief.seed`.
> The library route picks its row by seed; the solo route seeds
> `random.Random(brief.seed * 997 + j)` per attempt. The paragraph and bullets below
> describe the engine deleted at `128812bf` and are kept as history. Legality authority:
> `Tier3_Design/counterpoint_solver_legal_set.md`; retirement record:
> `Tier3_Design/subject_generator_retirement.md`.

For imitative models, runs the full CP-SAT subject-pair pipeline:
harmonic skeleton → kopfmotiv rhythm enumeration → kopfmotiv search →
answer derivation → countersubject solve (twice for three-voice) → pair
quality gating. Returns a `GeneratedSubjectPair` (subject/answer/CS
degrees, durations, pitch levels, transforms, zones, cell catalogue,
stretto offset). Figuration models return `None` and generate their own
figuration at render time.

- `generate` — `src/subject_generator/generate.py:1110` — public API;
  deterministic retry loop with the D013/R015 statement-walk gate
  (lowest-index passer wins, byte-identical to v1).
- `_generate_raw` — `generate.py:164` — derives the per-attempt seeds
  and runs the CP-SAT pipeline.
- `_prepare_seed` — `generate.py:238` — per-seed setup (skeleton,
  rhythm enumeration, kopfmotiv search, objective weights).
- `generate_countersubject` — `src/subject_generator/countersubject.py:145`
  — CP-SAT solve for the CS with the prefix fixed.

**RNG:** `base_rng = random.Random(brief.seed)` (line 180) derives
SEED_COUNT attempt seeds; each `random.Random(seed)` (line 247) drives
skeleton choice, kopfmotiv search, CS solves, and the codetta draw. No
unseeded `random()`. Output is byte-identical per seed. **Pre-`.note`.**

**Notes:** D013/R015 feasibility gating lives *in the generator*
(generate.py ≈ 931–1041), so a pair never escapes with octave-invariant
parallels or unprepared dissonances. Gesture-seeded subjects carry
realised pitch-level coupling into the CS solver (#0028) to avoid
parallel-dodging.

### Stage 4 — Plan the form  ·  `src/planner`

`formal_planner.plan()` assembles the complete `FormalPlan`: the
dramaturgic arc (tension curve, climax bar, register apices), the key
journey with bar allocation, cadence placement and selection per
tension, the harmonic grid by bar ownership, and — for consorts — the
texture-function schedule (voice roles per phrase via a constrained DP).

- `formal_planner.plan` — `src/planner/formal_planner.py:265` — the
  orchestrator; seeds all form-level draws, delegates to
  `model.plan_spine` and `model.build_spans`.
- `arc_planner.plan_arc` — `src/planner/arc_planner.py:77` — arc from a
  named tension-curve template (`data/rhetoric/tension_curves.yaml`).
- `build_function_schedule` — `src/planner/function_preferences.py:443`
  — consort role assignment (lead/follow/inner/lowest) per phrase.

> **Corrected 2026-09-14 — the third bullet, and the paragraph's last clause, are dead.**
> There is no texture-function schedule and no constrained DP. The contrapuntal-function
> model (the road2 lead / follower / walking / filler schedule) was the failed direction and
> was excised entire at `86f059ca` (2026-06-28): `function_preferences.py`,
> `function_schedule.py`, the `FunctionSchedule` class, the `FUNCTIONS` vocabulary
> constants, `data/texture/*.yaml`, the plan's `function_schedule` field and the driver's
> build/wire, plus the three-voice consort ensembles. Nothing replaced it INSIDE the plan —
> `FormalPlan` (`src/common/domain_form.py:21`) carries no role schedule. The one surviving
> consumer was the render-mix lead, rewired to the subject/entry rotation (`lead_timeline`,
> `src/mix/mix_resolve_timeline.py:34`, stage 8 — the #0108 fix: the duck now tracks the
> active material). The kept planner-side lead source is `LeadSchedule`
> (`src/common/domain_plan.py:147`), drawn at `src/planner/entry_planner_sequence.py:37`.
> (Line cites re-pointed 2026-09-30 at the parts core's WS.)
>
> What `plan` really does, in order: `_resolve_body_length` (genre bounds + the conditional
> close draw) → `arc_planner.plan_arc` → `model.plan_spine` (key journey + cadences, owned
> by the Form-axis grammar, not by the planner) → `model.build_spans` → the model's
> invariant subset (`src/planner/plan_invariants.py`) → the harmonic grid over the spans → the appended close
> (`src/close/close_append.py`, `Tier3_Design/unified_close.md`), which is why
> `total_bars` is the PIECE after the append while `body_bars` stays what the model
> declared.

**RNG:** all remaining form RNG is consumed here, via salted draws —
form bars (`SEED_FORM_BARS_SALT`), key-arrival jitter
(`SEED_FORM_JITTER_SALT`), interior cadence variant (`SEED_CADENCE_VARIANT_SALT`),
the final cadence's own variant (`SEED_CADENCE_FINAL_SALT`, #0346 — drawn before the body
too, where `--bars` and the mined length route read its span)
and content variant (`SEED_CONTENT_VARIANT_SALT`). Every stream is
`random.Random(brief.seed + <SALT>)` — plain integer addition, a fresh
throwaway `Random` per draw; nothing in the tree derives a stream by XOR.
After this stage the plan is fully decided. **Pre-`.note`.**

### Stage 5 — Render the lines  ·  `src/exordium`, `src/entry`, `src/cadence`, `src/episode`

Executes the plan into absolute-time `Note` objects (onset, duration,
MIDI pitch, voice, degree). Four renderers run from `compose()` in
sequence; their outputs are concatenated and sorted by `(onset, voice)`.

- `render_exordium` — `src/exordium/exordium_span.py:38` — the
  exposition (subject, answer, CS statements).
- `render_entry` — `src/entry/entry_renderer.py:105` — development /
  peroration entries (statement, inversion, stretto, fragmentation).
- `render_cadence` — `src/cadence/cadence_renderer.py:128` — formulaic
  cadence stamps (PAC/HC/IAC/DC) from template degrees + planner octaves.
- `render_episode` — `src/episode/episode_renderer.py:187` — adaptive
  episodes (repetition + free-tail solver), with seam-contract pitch
  guards.

**RNG:** none — fully deterministic execution (A005). No `random` import
appears in any of the four renderer files. **Pre-`.note`.**

**Notes:** cadences render **before** episodes (seam contract #0008,
explicit driver comment ≈ line 806) so the episode solver can see the
boundary verticals and avoid parallel seams. Every pitch is explicit
`(degree, octave)` (L025); octave-in-compass seating reads the planner's
octaves, it never re-infers from proximity. Each renderer asserts its
notes fall inside the section window (R016).

### Stage 6 — Check & score  ·  `src/checker`, `src/scorer`

Validates the rendered piece and computes an evaluation dashboard.
Neither aborts the piece: the checker reports faults (errors gate
acceptance downstream; warnings stay in the trace), the scorer is purely
informational.

- `check_piece` — `src/checker/piece_checker.py:88` — detects all hard
  faults (range, spacing, parallels, dissonance, crossing, chromatic
  warrant); severity-tiers per D012.
- `for_simultaneous_pairs` — `src/checker/piece_checker.py:767` — the
  Strasheela-style applicator: the single locus of sustain-aware
  common-offset pair sampling (A007/D013), shared with at-source
  generators so they stay byte-identical (#0023/#0028).
- `score_piece` — `src/scorer/evaluation_scorer.py:49` — dashboard
  (never fails): smoothness (`_smoothness`, line 84), harmonic quality
  (`_harmonic_quality`, line 114), key correlation.

**RNG:** none. **Pre-`.note`.**

**Notes:** D012 severity is contextual — e.g. unprepared dissonance is an
error at cadences, a warning elsewhere; the checker is the sole
authority. Only `error`-severity faults count toward acceptance (driver
≈ lines 912–915); warnings are traced but not gating.

---

## 3. The boundary — `.note` is engraved

`_write_note` (`src/exordium/exordium_writer.py:1026`, called from
`src/driver.py` ≈ line 1020) writes the mechanical note list to the
`.note` file. This is the A005 cut: everything above is composition
(deterministic per seed); everything below is performance rendering and
may use RNG without changing the score.

---

## 4. Perform & render (RNG permitted, score unchanged)

### Stage 7 — Humanise  ·  `src/humanisation`

Reshapes the mechanical notes into a performance: micro-timing (rubato,
agogic, melodic lead, motor), velocity dynamics (phrase envelope, metric
weight, harmonic tension, contour, balance), and articulation (duration
gating). An `intensity` (0–1) linearly interpolates every adjustment
toward neutral, so a render is replayable at any intensity without
recomposing.

- `humanise_with_articulation` — `src/humanisation/engine.py` — entry
  point; runs analysis then the three passes.
- `apply_timing` — `src/humanisation/timing.py:259`.
- `apply_dynamics` — `src/humanisation/dynamics.py:156`.
- `apply_articulation` — `src/humanisation/articulation.py:120`.
- `build_contexts` — `src/humanisation/analysis.py:478` — derives
  per-note metric/melodic/harmonic/phrase/voice context.

**RNG:** the sanctioned post-boundary exception. The shipped code is
still deterministic (no stochastic-drift model built yet); the 2026-06-22
ruling permits render-time RNG here because A005 bounds the engraved
music, not the performance. The `.note` is written from the mechanical
events *before* humanisation reshapes the MIDI events. **Post-`.note`.**

**Notes:** the layer is domain-decoupled (A006) via a `SourceNote`
protocol and takes phrase/thematic structure as parameters rather than
importing domain types — it is portable.

### Stage 8 — Render MIDI + mix  ·  `src/mix`, `src/exordium` (`exordium_writer`)

Turns the (optionally humanised) events into a `.mid`, applying
performance features (chord roll, keyswitch phrasing) and, for consorts,
the ducking/lead mix plan. Writes both the mechanical `.note` and the
performed `.mid`.

- `humanise_events_and_articulation_from_sidecar` — `src/driver_sidecar.py` —
  applies the humanisation pass (the one RNG-exception locus).
- `_write_mid` — `src/exordium/exordium_writer.py:902` — emits the MIDI:
  program changes, note on/off, optional CC curves (dynamic + ducking),
  chord-roll/keyswitch transforms. (Called from `src/driver.py` ≈ 1021.)
- `resolve_mix_plan` — `src/mix/resolve.py:116` — builds per-voice lead
  spans and level rides from the consort, deterministically.
  **Corrected 2026-09-14:** the `function_schedule` parameter was dropped at
  `86f059ca` together with the function model itself. The lead timeline now
  foregrounds the most-recent subject ENTRY per phrase via `lead_timeline`
  (`src/mix/mix_resolve_timeline.py:34`, re-pointed 2026-09-30 at the parts core's WS; chosen
  by `resolve._timeline`). That
  was the #0108 fix: the duck tracks the active material. The subject-statement
  exemption is unchanged. Since the parts core's K3 (nvoice_parts.md S80, A26) a
  plan with no entries reads its owner schedule (`owner_timeline`, the spun Forms)
  or else its figuration carriers (`carrier_timeline`, `src/mix/mix_resolve_carrier.py`;
  a span naming no lead part rides the formation's first part,
  `resolve_mix_plan(first_part=Formation.first_in_order())`, since K12, nvoice_parts.md S10.6 item 155);
  the old "voice 0 for subject-free genres" default is refused (render_mix.md §4.1).
- `_apply_played_length` — `src/exordium/exordium_played_length.py` —
  reshapes note lengths + lead/duck velocity from each note's articulation record
  (label, shaping, written rest) for any consort render (the mix `fill` x the player's
  shaping; not keyswitch-only — operator 2026-07-09).

**RNG:** none beyond the humanisation it invokes (deterministic per
intensity, no seed). **Post-`.note`.**

**Notes:** repeats (A004) are expanded here, post-humanisation — the
`.note` is composed once, the `.mid` performs the repeat twice. The mix
(ducking/lead timeline) fires for consorts only; keyboard carries no mix
and stays byte-identical to legacy. Keyswitch phrasing reshapes lengths
only when `target.artic_mode == keyswitch` *and* a mix is present.

### Stage 9 — Synthesize audio  ·  `tools/reaper_render.py`

Converts the `.human.mid` to audio: the consort path assembles a REAPER project
from per-voice track templates and renders it headless (Plogue Sforzando
recorder consort). `tools/compose.py` reaches it by `--publish` (into the bundle) or
`--render` (beside the plain compose outputs), both through
`publisher.render.render_flac`, which shells out to this tool; a plain compose stops
at Stage 8.

- `build_project` — `tools/reaper_render.py:486` — assembles the `.rpp`
  from per-voice track specs + optional reverb aux + render settings.

**RNG:** none — pure synthesis. **Post-`.note`.**

**Notes:** unlike the checker's musical faults (D015), a render fault THROWS, never
degrades: a missing fx_source or reverb IR, a dead-flat cc render, a silent FLAC, or
audio not in the declared temperament each abort the render (`publisher/render.py`).

---

## 5. Source map (quick navigation)

| Stage | Owns | Entry function | Where |
|---|---|---|---|
| 1 Resolve brief | `src/brief` | `resolve` | `brief/brief_resolver.py:47` |
| 2 Choose Form model | `src/composition_model` | `get_model` | `composition_model/__init__.py:29` |
| 3 Draw subject | `src/subject_source_dcp.py · counterpoint` | `DcpSubjectSource.generate` | `subject_source_dcp.py:130` — was `subject_generator/generate.py:1110`, deleted @`128812bf` |
| 4 Plan the form | `src/planner` | `formal_planner.plan` | `planner/formal_planner.py:265` |
| 5 Render the lines | `src/exordium · entry · cadence · episode` | `render_exordium` / `render_entry` / `render_cadence` / `render_episode` | `exordium/exordium_span.py:38`, `entry/entry_renderer.py:105`, `cadence/cadence_renderer.py:128`, `episode/episode_renderer.py:187` |
| 6 Check & score | `src/checker · scorer` | `check_piece` / `score_piece` | `checker/piece_checker.py:88`, `scorer/evaluation_scorer.py:49` |
| — `.note` | `src/exordium` | `_write_note` | `exordium/exordium_writer.py:1026` |
| 7 Humanise | `src/humanisation` | `humanise_with_articulation` | `humanisation/engine.py` |
| 8 Render MIDI + mix | `src/mix · exordium` | `_write_mid` / `resolve_mix_plan` | `exordium/exordium_writer.py:902`, `mix/resolve.py:116` |
| 9 Synthesize audio | `tools/reaper_render` | `build_project` | `tools/reaper_render.py:486` |

Driver call order (read this if a line number above looks stale):
`compose()` in `src/driver.py` calls resolve → get_model/generate_pair →
`formal_planner.plan` → `model.render_body` (exordium + entries) →
`render_cadence` (before episodes) → `render_episode` → `check_piece` →
`score_piece` → [`_write_note` ≈ line 1020] →
`humanise_events_and_articulation_from_sidecar` → `_write_mid`.

---

## 6. See also

- `design.md` §5 — the two-layer (Specification / Realisation) rationale
  this pipeline implements.
- `archive/planner_architecture.md` (archived 2026-09-15) — declare-then-fill, the skeleton
  concept, seam threading. **Read its 2026-09-14 banner first:** the
  FormalRegion/SectionSpec/PieceSkeleton structure it teaches never landed and
  is contradicted by `Tier1_Normative/definitions.md` §17 (spans, not sections);
  the declare-then-fill doctrine itself still holds.
- `subject_architecture.md` — the subject/pair generation pipeline (stage 3).
  **Read its 2026-09-14 banner first:** it specifies the engine deleted at
  `128812bf`. Live authority:
  `Tier3_Design/counterpoint_solver_legal_set.md`.
- `Tier5_Guides/humanisation.md` — the performance pass (stage 7).
- `Tier1_Normative/laws.md` — A005 (RNG/determinism), A004 (repeats),
  D012 (severity scoping), D015 (faults never abort), L025 (explicit
  octaves).
