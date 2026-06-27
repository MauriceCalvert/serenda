# Completed

## 2026-06-21 19:20 — #0028 root cause: unify the gate / CS-selection statement predicate

Diagnosed why mined (and curated) head gestures keep getting dropped to
enumerated subjects, and fixed it canonically.

**Root cause (operator's smell: "two slightly different pieces of code"):**
the pair gate (`generate._attempt_pair`) and the CS-selection filter
(`countersubject._cs_realised_clean`) were two copies of "is this statement
clean", and they had DRIFTED on two axes:
1. **Fault kinds.** The gate gained a home-key crossed-minor-2nd reject
   (`reject_crossed_minor_second: 1`, #0067); the selection filter never
   mirrored it -- it checked only parallels/dissonances.
2. **Anchor.** The gate realises the pair at subject oct 5 / cs oct 4 (the
   tight canonical texture, where crossing is real); the filter realised the
   cs at oct `5 - n_fixed` = oct 3 -- two octaves down, where a crossing
   cannot occur. Parallels are octave-invariant so this never mattered for
   them; crossing is octave-SENSITIVE, so the filter was structurally blind to
   it.

So the solver picked a CS it judged clean, the gate rejected it on the
crossing, and -- the head being gesture-fixed -- the retry escaped to an
enumerated subject. Confirmed end-to-end: `bach_chromatic_10` (mined chromatic,
82% minor-habitat) led Klage/Am/3331, rejected on `crossed_minor_second`,
fell back.

**Canonical fix:** one authority, `generate.statement_pair_faults(subject, cs,
brief)` -- parallels/dissonances in every journey-mode key + the home-key
crossed 2nd, at the gate's anchor. Both `_attempt_pair` and `_cs_realised_clean`
(subject-vs-cs pairing) call it; they can no longer drift. Extracted via thin
shared helpers (`_realise_statement_notes`, `_statement_hard_faults`); the
`_pair_statement_faults` / `_realise_pair_statement` wrappers stay for tests.
The answer pairing keeps its parallel-only pairwise check (#0056).

**Result:** `bach_chromatic_10` now SURVIVES to render on Klage/Am/3331 (0
errors) -- the mined minor-habitat chromatic head finally reaches output, the
2.3 steer's selection made audible.

**Acceptance.** Gate path byte-identical (Full/42 .note diff clean);
enumerated CS selection untouched (`_cs_realised_clean` runs only for
coupled/gesture solves). Falsifiable guards (sg_generate_test):
`check_cs_selection_agrees_with_gate_on_crossing` and
`check_statement_pair_faults_is_the_superset_authority` -- a re-divergence
fails them. Full suite 584 passed / 3 skipped, validate.py OK. #0028 updated
(Predicate drift closed).

## 2026-06-21 18:25 — composer_gesture_steering Phase 3.2: lab key palette + steering-cycle status

**Phase 3.2 (lab key dropdown -- full palette with suggestions).** The
`#homekey` dropdown was filled from the affect's `key_set` only. It now offers
all 24 keys (both modes) via `fillKeySelect` (`tools/lab/static/index.html`):
an `auto` option, then a "Suggested" optgroup (the affect's `key_set`), then
"Major"/"Minor" optgroups for the rest. Keys are spelled so every root parses
in the resolver's sharp/flat tables; `auto` still picks from `key_set`. With
§3.1 mode resolution, forcing e.g. `Ebm` on a major affect now correctly runs
the piece in minor. Lab/serve tests green (presentation only; no compose-path
change).

### composer_gesture_steering cycle status

Delivered this cycle (each its own commit, suite green + validate.py OK):
- **Phase 1** -- per-composer miner + tonal-habitat provenance (`gestures/`).
- **Phase 2.1** -- affect gesture allow-list removed at source; #0069 filed.
- **Phase 2.3** -- affect/mode congruence head steer, wire-but-zeroed.
- **Phase 3.1** -- mode resolved from a forced home_key.
- **Phase 3.2** -- lab full key palette.
- **Phase 2.2** (composer = pool selection) was already wired via
  `SERENDA_HEAD_GESTURES`; the per-composer files (Phase 1) make the lab union
  meaningful. No new code needed.

Deliberately NOT done this cycle (gated, by design):
- **Phase 2.4 -- tail congruence soft cost.** Adds a term to the CORE CP-SAT
  continuation objective (`solver.py`, closing region near the `closing_degrees`
  slot, mirroring the line-span soft cost). The doc defers its congruence
  SIGNAL ("contour-direction / register / mode-character") to implementation
  time and puts its weight under §8 operator-audition gates. Guessing a CP-SAT
  term before the head steer (2.3) is auditioned is premature (the head steer's
  ear verdict should shape the tail) and a regression risk to the core solver.
  Do it as a deliberate pass once 2.3 is heard, with the signal chosen by ear.
- **Phase 3.3 -- audition sort knob.** Presentation-only ("and/or" in the
  spec); the audition surface already sorts by rank. Low-value follow-up.

**Next operator step:** audition 2.3. Build a mined pool
(`gestures/tools/build_pool_yaml.py --composers <c>`), point
`SERENDA_HEAD_GESTURES` at it, raise `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT`
on a minor brief, and judge by ear whether minor-habitat openings start leading
minor pieces. That verdict scopes 2.4.

## 2026-06-21 18:05 — composer_gesture_steering Phase 2.3: affect/mode congruence steer (wire-but-zeroed)

Implemented §2.3: a soft steer that nudges gesture selection toward the
piece's resolved mode, on the existing gesture-pool channel.

- `gestures.py`: `GestureSeed` gains `minor_affinity` (fraction of a mined
  gesture's occurrences in minor keys, None for the hand-authored vocabulary);
  `load_head_gestures` parses it from `provenance.habitat.mode_distribution`
  (defensive -- external pool YAML); `mode_congruence(piece_mode, affinity)`
  returns [0,1] (the affinity in a minor piece, its complement in major, 0 when
  no habitat).
- **Channel correction (what the doc's "add to score" did not address):** the
  kopfmotiv pool is *shuffled* and selection runs off a POSITIONAL promotion,
  so a score bonus is inert for selection (and an inert wired cost is exactly
  what the queue-drain bar forbids). The congruence therefore rides the same
  positional channel `gesture_pool_bias` uses: a congruent gesture is pulled
  further to the front by `congruence * GESTURE_MODE_CONGRUENCE_WEIGHT`. The
  doc says "on the existing GESTURE_POOL_BIAS channel" -- the positional
  promotion IS that channel.
- New tunable `gesture_mode_congruence_weight` (default 0.0,
  env `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT`), audition-set.
- `build_pool_yaml.py` now emits `provenance.habitat.mode_distribution` per
  pool entry, so a mined pool carries the habitat the steer reads (the loader
  reads exactly that path; hand-authored entries have none -> no steer).

Falsifiable fixtures (sg_gestures_test): `_minor_affinity` parsing (incl.
0/0 -> None); `mode_congruence` values; the weight is 0.0 by default; the steer
PROMOTES a minor-habitat gesture to lead a minor piece when the weight is
raised; and is INERT when zeroed (swapping the two seeds' affinities leaves the
pool order identical).

**Acceptance.** Wire-but-zeroed verified: `briefs/full.yaml` seed 42 .note is
byte-identical pre/post 2.3 at the default weight. gestures 31 green, serenda
suite green, validate.py OK.

**Operator audition (next, §8, by ear).** Build a mined pool
(`tools/build_pool_yaml.py --composers <c>`), point `SERENDA_HEAD_GESTURES` at
it, raise `SERENDA_GESTURE_MODE_CONGRUENCE_WEIGHT` on a minor brief, and listen:
do minor-habitat openings start leading minor pieces? The weight is a taste
knob, not data.

## 2026-06-21 17:30 — composer_gesture_steering Phase 3.1: resolve mode from a forced home_key

Implemented §3.1. Before: `mode = affect_data["mode"]` and a forced `home_key`
was used verbatim, so forcing `D#m` on Freude silently yielded D# *major* (the
trailing `m` was dropped and the affect's mode won). Now `mode` is RESOLVED:
when `home_key` is forced (and not the `auto` sentinel), mode is parsed from
the key string (`endswith('m')` -> minor; no note name ends in `m`); `auto` or
an omitted key keeps the affect's mode and draws from its `key_set`. Because
every downstream consumer reads the single `mode` variable -- the key journey,
the cadence labels (`i`/`v` vs `I`/`V`), and the §2.3 gesture steer to come --
resolving it once at the home_key site keeps the whole chain coherent. Also
fixes a latent bug: `home_key: auto` was previously taken as a literal key.

Accepted consequence (per the design): the affect's melodic knobs stay tuned
for its native mode, so forcing the opposite mode runs them uncalibrated --
mechanically valid, the operator's call.

Falsifiable fixtures (brief_resolver_test): forced minor key flips a major
affect to minor (and the subject_key_path tonic follows); forced major flips a
minor affect; `auto` keeps the affect mode and resolves to a real key; a
same-mode forced key does not spuriously flip. Acceptance corpus unaffected
(briefs/full.yaml forces `C` on the major `Full`, mode unchanged).

serenda suite green, validate.py OK.

## 2026-06-21 17:05 — composer_gesture_steering Phase 2.1: remove the affect gesture allow-list

Implemented §2.1 of `docs/Tier3_Design/composer_gesture_steering.md`: the
`#0027` affect-owned `allowed_gestures` hard gate is removed at source
(steer-not-dictate; it was a hard reject on a soft property, L003, and it
collided with any swapped mined pool). Curated gesture seeds now enter the
kopfmotiv pool UNCONDITIONALLY, constrained only by the hard e/f/g legality
and the D013/R015 statement walk; character is shaped softly by
`gesture_pool_bias` (and, next, the affect/mode congruence steer).

Removed: the `allowed_gestures` field (`common/domain.py`), its
parse/validate (`brief_resolver.py` + the now-unused `load_head_gestures`
import), the kopfmotiv admission gate, and the `allowed_gestures:` blocks in
all 9 affect YAMLs. Updated: `generate.py` / `sg_constants.py` /
`sg_tunables.yaml` comments + the #0028 fallback WARN; the
`affect_gesture_admission.md` / `subject_gestures.md` docs (superseded
banners); `full.yaml` header. `#0027` flipped to `superseded`.

**Falsifiable fixtures:** `sg_gestures_test.check_search_admits_every_gesture_no_allow_list`
(a former-unlisted gesture is now admitted -- a re-introduced gate fails it)
and `check_gesture_bypasses_interest_gates`. The 4 brief_resolver allow-list
checks (which tested the removed plumbing) were deleted.

**Risk verification (the §2.1 feasibility-shift risk).**
- Acceptance corpus **byte-identical**: `briefs/full.yaml` seeds 42 and 3331
  diff clean (.note) pre/post removal. The `Full` affect's allow-list listed
  all 23 gestures, so the gate was inert there -- the removal cannot change
  its output, and provably does not.
- Legacy `briefs/v1_2_klage_am.yaml` seeds 99/2026: render 0 errors
  (subjects may differ -- a now-admitted gesture can lead -- but stay clean).
- **One regression, filed as #0069:** legacy `v1_freude_c` seed 13 now hard-
  aborts in the episode renderer (`episode_renderer.py:1858`, "Joint pair
  solve failed at rep 0"). The gesture `rhythmic_dotted_4` (never in Freude's
  old list) leads a subject that passes the statement walk but is
  episode-infeasible; the renderer asserts instead of degrading (a D015
  violation the allow-list was masking). Independent of the gesture work;
  out of scope for the removal. (`full` seed 13 still hits the pre-existing
  #0030 retry-exhaustion, unrelated.)

**Bob (perceptual).** On the acceptance corpus there is nothing new to hear:
Full/{42,3331} are bit-for-bit the same line, same entries, same close. The
character question -- do the affects that previously hand-picked their
openings sound better or worse now that every opening is on the table -- is
exactly the subjects-tab audition this change sets up, and it is the
operator's ear to call, per affect, not mine.

**Chaz (architectural).** `Full` admitted the entire vocabulary by name, so
`if seed.name not in brief.allowed_gestures: continue` never fired for it;
deleting the gate is a no-op on that path and the .note hashes confirm it.
The live delta is confined to affects whose list was a strict subset
(Freude, Klage, ...), where the admitted-seed set grows. One such grown set
(Freude+seed 13) selects `rhythmic_dotted_4`, whose subject the episode joint
solve cannot realise at rep 0; the renderer's hard assert (not a graceful
subject-reject) is the single point that turns a feasibility miss into a
pipeline abort -- root cause is `episode_renderer.py:1858`, not the gesture
layer. Filed #0069.

serenda suite 578 green, validate.py OK (68 findings).

## 2026-06-21 16:10 — composer_gesture_steering Phase 1: per-composer miner + habitat provenance

Implemented Phase 1 of `docs/Tier3_Design/composer_gesture_steering.md` in the
`gestures/` workspace. The miner was Bach-only (imitative-genre filter) emitting
one flat `mined_head_gestures.yaml` with a single `example` per figure. It now:

- **Uniform extraction (1.1):** deleted `BACH_IMITATIVE_LIKE`; every composer is
  mined the same way (the opening of every piece, no genre filter), comparable
  by construction. One `COMPOSERS` constant replaces two duplicated lists.
- **Per-composer split (1.2):** `run_mine_heads.py` loops all 9 composers; each
  is scored against the pool of the rest and emitted to
  `out/<composer>_head_gestures.yaml`, entries named
  `<composer>_<archetype>_<direction>_NN`. The lab union of selected composers
  is collision-free by construction.
- **Full provenance (1.3):** `Occurrence` carries inferred `tonic`/`mode` and a
  per-window `is_chromatic`; `MinedFigure` exposes `mode_distribution`,
  `key_distribution`, `chromatic_fraction` as computed properties (no stored
  state to drift). `emit` replaces the single `example` with `examples` (every
  occurrence, sorted) plus a `habitat` block. Provenance keys are
  composer-agnostic (`occurrences`, not `bach_occurrences`).
- **Canonical/DRY (A007):** the two duplicated mining cores (`run_mine_heads`,
  `build_pool_yaml`) and three `_pool`/`_contourize` copies are unified into one
  `pipeline/collect.py` (`mine_composer`, `collapse_by_contour`, `pool_tables`,
  `score_against_others`, `collect_per_composer`); the scorer is renamed
  composer-agnostically (`own_*`/`freq_own`). `compare_composers`, `run_mini`,
  `build_pool_yaml` all route through it.

**Falsifiable fixtures (1.4):** new `habitat_test.py` (7 checks: minor-only ->
minor-weighted mode, major-only -> major, inverted-label rejected, chromatic
fraction counts, key_distribution per tonic, sorted-most-common) and
`emit_test.py` (3 checks: examples lists ALL occurrences sorted, names carry the
composer prefix, a distinctive figure lands in the target composer's file and
NOT another's). gestures suite 31 green (was 21).

**Pipeline run (real corpus, all 9 composer DBs built from bach/scarlatti +
all.db contemporaries).** Bach's top distinctive head is an ascending chromatic
step-pair concentrated in minor keys (F#m/Bm/Fm/Am/Em...), `chromatic_fraction`
1.0 — the melodic-minor/chromatic-fourth inflection, recognisably Bachian, and
the habitat routes it to minor exactly as the steer needs. Chromatic detection
verified across the corpus (24 fully-chromatic entries, 110 diatonic). Small
corpora (corelli/pachelbel/rameau) emit 0-1 candidates as the spec's §6.4
accepts.

Generate side untouched (the allow-list removal + congruence steer are Phase
2/3, next). serenda suite 581 green, validate.py OK.
## 2026-06-21 23:33 — Lab user manual (musician-facing) + #0068 (derive popups from it)

Wrote `tools/lab/MANUAL.md`: a complete, one-paragraph-per-knob reference
for the lab, in plain musical language (no engine jargon — no
solver/reward/penalty/pool talk), covering every curated AND scanned
control across all eleven knob panels plus the gesture-pool and
tension-curve editors. Audience: trained musicians, light/witty tone.

Filed **#0068** (open, medium, A007): the lab's hover help is hand-copied
in `manifest.yaml` (`desc`/`scan_docs`/`scan_desc`) and has drifted from
the manual — four show-all controls (`reject_crossed_minor_second`, the
three `line_span_*`) display a wrong generic "weight vector" tooltip, and
`leading_tone_bonus`/`figure_target_cost` show blank. The finding requires
the popups be **derived on-the-fly from `MANUAL.md`** (single source of
truth): per-knob anchors keyed by `<rel_file>::<key>`, a resolver in
`build_manifest`, removal of the duplicated prose from `manifest.yaml`, and
falsifiable coverage/regression tests. The mislabel defect is subsumed.

No code or composition changed — documentation + tracking only, so no
pipeline run / Bob→Chaz checkpoint. `validate.py` OK (68 findings valid).

## 2026-06-21 14:48 — B1/#0061 register-aware transposition chooser: NEGATIVE result (reproduces the spacing regression)

Built the register-aware same-key transposition chooser the operator
selected for B1. Landed wire-but-zeroed (`EPISODE_TRANSPOSITION_VARIETY`,
default False), byte-identical on Full/{13,42,3331} (.note + .trace all
diff clean vs the stashed baseline). Suite 585 green, validate.py OK.

**Lab audition (gate flipped True locally, reverted after).**
- **42 / 3331: byte-identical to gate-off** — no variety produced. Their
  episode register bands are too narrow for the capped drift + margin, so
  every same-key episode falls back to the safe +1. (The "variety collapses
  to the constant" risk flagged in #0061's direction, realised.)
- **13: REGRESSED 2 → 16 warnings** (14 spacing + 2 pre-existing crossings)
  — the *exact* failure the 2026-06-19 blind-flip hit. The bars-11-16 G
  episode (gap_idx 1) took the descending step; at bar 12 voice 1 dove to
  **G2 (43)** while voice 0 held **G5 (79)** — 36 st apart, past the 30-st
  ceiling.

**Bob (perceptual):** the armed seed-13 episode tears a hole in the middle
of the texture — two thin lines three octaves apart with nothing between,
the opposite of the close two-part weave the rest of the piece keeps. Not
shippable. 42/3331 unchanged (no variety to hear).

**Chaz (architectural):** the binding constraint is **inter-voice spacing**,
not single-voice register. `_assign_octaves` octave-normalises each voice
*independently* into its own band; under a descending sequential
transposition the follower wraps to a lower octave at its band floor while
the lead does not, decoupling the pair and blowing the spacing ceiling. A
single-voice (lead-only) drift check is structurally blind to this — and
even a two-voice band check would only approximate it, because the divergence
is produced by the per-voice octave wrap downstream of the planner decision,
in `_assign_octaves`/the renderer. This is the second independent attempt to
fall to the same root cause. Diagnosis recorded in #0061; direction is now
an operator decision (spacing-aware model vs the register-safe
follower-transform lever vs shelve post-v1).

**Operator ruling: close #0061 `wontfix`.** Two independent attempts fall to
the same spacing-decoupling cause; the genuine fixes cost more than this
low-sev post-v1 note is worth now. The wire-but-zeroed scaffolding was
**reverted** (no dead code shipped); only the sharpened diagnosis + this log
are committed. The episode transposition stays the constant ascending step.

