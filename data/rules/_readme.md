# rules

The **counterpoint / species rule set and the calibration knobs** for the subject generator and
the constraint-relaxation hierarchy. A mix of two things that a reader must not confuse:

- **Wired** — three files a live consumer actually loads: `sg_tunables.yaml` (subject-generator
  calibration, `src/theory/sg_constants.py`), `cs_weights.yaml` (countersubject expressive
  weights, `src/subject_generator/countersubject.py`), and `relaxation_order.yaml` (the R014
  relaxation tiers, `src/theory/relaxation.py`). Editing a value in these **changes output**.
- **Reference catalogue** — `intervals.yaml`, `hard_constraints.yaml`, `soft_constraints.yaml`,
  `rewards.yaml`, `species_i.yaml`, `doubling.yaml`, and `metadata.yaml`. These are the
  declarative Fux/Kirnberger/Marpurg rule corpus, split out of the now-**deprecated**
  `counterpoint_rules.yaml` per M007 (2026-03-10). **No Python module loads them** (verified by
  grep across `src/`, `tests/`, `tools/`): the live counterpoint prices are enforced numerically
  elsewhere — vertical/melodic costs in `data/episode/solver_config.yaml` (the episode beam
  search), subject/CS costs in the two wired files above — and fault **detection** is hand-coded
  in `src/checker/`. They remain the human-readable spec of the rule IDs, and `relaxation_order.yaml`
  cites their `source:` IDs, but nothing reads their detection strings, costs, or rewards at run
  time. Treat a change here as a documentation edit, not a behaviour change.

The deprecated `counterpoint_rules.yaml` is a tombstone — a comment pointing at the split files,
"Do not add content here. Do not import this file."

## Wired files

### `sg_tunables.yaml` — subject-generator calibration

Loaded at import by `src/theory/sg_constants.py`; every key is consumed by a solver term, a gate,
or a pool bound (the 2026-07-21 knob diet removed the dead ones). Values are the frozen v8
behaviour — **editing them changes generator output** (ruling 3). `int`/`float` accessors assert
per key; three load-time invariants (`assert_knob_invariants`) keep a soft limit below its hard
cap.

- `kopfmotiv_span_fugue` (5) / `kopfmotiv_span_inv` (9) — max kopfmotiv pitch span (diatonic
  steps) for fugue vs invention subjects. Each must be `>= km_leap_floor_diatonic` or the
  enumerated head pool is empty.
- `subject_max_span_diatonic` (14) — total subject span ceiling; `span_soft_limit` must sit below
  it.
- `cs_max_descent_diatonic` (3) — max net descent of the countersubject.
- `tonic_max_recurrence` (2) — tonic repetitions allowed in the subject.
- `km_tonic_max_count` (1) — tonic occurrences allowed in the kopfmotiv.
- `km_min_characteristic_leaps` (1) — realised leaps the kopfmotiv must contain.
- `km_leap_floor_diatonic` (3) — smallest interval counting as such a leap (3 = a fourth).
- `km_max_notes_offset` (3) — `km_max = subject_length_bars + this` (head-note ceiling).
- `phase3_subject_cap` (30) — subjects enumerated per kopfmotiv.
- `kopfmotiv_min_pool` (20) — pool refills below this size.
- `figure_weight` (100) — phase-3 CP-SAT reward for figure regularity.
- `ascending_bonus` (10) — reward for upward direction.
- `span_bonus` (30) — reward for a wide (soft-limited) range.
- `leap_bonus` (10) — reward for characteristic leaps (operator-ruled S=40/L=10, OD-2).
- `span_excess_penalty` (40) — penalty beyond the soft span limit.
- `span_soft_limit` (10) — preferred max span (diatonic steps).
- `stepwise_weight` (40) — the single stepwise lever for **both** voices (OD-2 "one lever, two
  voices"); the subject's effective reward is `round(stepwise_weight * affect step_bias)`, the CS
  uses it flat.
- `line_span_soft_target` (13) — preferred max line span (the two voices' coupling width).
- `line_span_excess_penalty` (25) — cost per diatonic step beyond the target.
- `line_span_safety_ceiling` (16) — hard pair reject only past this; must exceed the soft target.
- `gesture_pool_bias` (0.5) — soft score bonus for a curated head-gesture seed admitted to the
  kopfmotiv pool, and the shuffled-pool promotion fraction. Operator-ruled 0.5 (S1 audition);
  written with a decimal because fractional values are meaningful. `0` = gestures not instantiated
  (byte-identical v8); `1.0` = every surviving gesture outranks every v8 candidate.
- `contrary_motion_bonus` (30) — countersubject CP-SAT reward for contrary motion.

### `cs_weights.yaml` — countersubject expressive weights

Loaded by `src/subject_generator/countersubject.py` (`_load_cs_weights`, cached). **Defaults to
zero for each key when the file or key is absent**, so v8 output stays byte-identical until the
operator moves a weight; the current file moves them off zero (v1.2 Phase R item 7). Values are
`int`. Scale reference: `contrary_motion=30`, `leap=20`, `figure=100` (`sg_constants.py`).

- `suspension_chain_bonus` (60) — reward a chain of linked suspensions above the subject.
- `suspension_individual_bonus` (40) — reward each single suspension.
- `strong_beat_dissonance_penalty` (25) — price an unprepared strong-beat dissonance at a
  fixed-voice attack during a CS sustain (#0036/#0092); sits below the two suspension bonuses so
  the solve prefers a real suspension, then a clean consonance, then a bare clash. (This third key
  is read too, though the header names only the two bonuses.)

### `relaxation_order.yaml` — the R014 relaxation hierarchy (as data)

Loaded by `src/theory/relaxation.py` (`load_relaxation_tiers`). Laws.md R014 mandates the
constraint-relaxation order be configurable data, not embedded if-chains (A001). The loader
asserts the file mirrors R014 **exactly** — eight tiers, ascending, the law's constraint IDs per
tier — so the data cannot silently drift from the law.

- `tiers` — required list of exactly 8 entries. Each:
  - `tier` — int, must equal its 1-based position (1 = never relax, 8 = relax first).
  - `label` / `note` — free-text rationale (not asserted against anything).
  - `constraints` — non-empty list of `{id, [description], source}`. Only `id` is load-checked:
    the set of IDs in each tier must equal R014's expected set (`_EXPECTED_TIER_IDS` in
    `relaxation.py`). `source` cites where the ID is defined (`hard_constraints.yaml`,
    `soft_constraints.yaml`, `species_i.yaml`, or `"R014"` for IDs that are policy decisions with
    no rule-file entry, e.g. `RANGE`, `DURATION`, `CROSS_RELATION`).

Tier order: 1 range/duration, 2 voice crossing, 3 parallel perfects, 4 cross-relations, 5
cross-bar repetition, 6 ugly melodic intervals, 7 consecutive same-direction leaps, 8 step
recovery after a leap. A companion guard (`assert_r014_ordering`) checks that any subject-generator
soft penalty pricing an R014 class respects the tier magnitude ordering; today no such knob exists
(`SG_PENALTY_TIERS` is empty), so that branch is dormant while the structural check stays live.

## Reference catalogue (declarative; no runtime loader)

The following describe the rule corpus but are **not** consumed by the engine. Kept accurate as
the spec; each entry carries a `source:` citation to the treatise it comes from (see `metadata.yaml`).

### `intervals.yaml`

Interval definitions and voice tessitura targets.

- `intervals` — `step_max` (2), `leap_small` (5), `leap_large` (7), `forbidden` (`[6,10,11]`),
  `consonant_perfect` (`[0,7,12]`), `consonant_imperfect` (`[3,4,8,9]`), `dissonant`
  (`[1,2,5,6,10,11]`), and named sizes `step`/`third`/`tritone`/`fifth`/`sixth`/`octave`. All
  semitone values.
- `voice_tessituras` — median MIDI pitch per voice (`soprano` 70, `alto` 64, `tenor` 57,
  `bass` 48); cost was to rise with distance from the median (L003).
- `interleaved_tessituras` — the Goldberg-style two-voice split (`voice_1` 70, `voice_2` 57).
- `spacing.max_gap` (24) — max semitone gap.
- `contour.max_interval` (9) — melodic contour preference.

### `hard_constraints.yaml`

Constraints whose violation renders a solution infeasible. Grouped `parallel_motion`,
`direct_motion`, `dissonance`, `voice_spacing`; each leaf has `description`, `detection` (the
condition), and `source`. IDs here (`parallel_fifth`, `parallel_octave`, `parallel_unison`,
`voice_overlap`, …) are the ones `relaxation_order.yaml` cites.

### `soft_constraints.yaml`

Constraints whose violation adds a `cost`. Grouped `hidden_parallels`, `voice_crossing`,
`spacing`, `melodic_intervals`, `repetition`, `motion_quality`, `range`. Each leaf has
`description`, a `cost` (or `cost_per_semitone`), an optional threshold (`threshold_semitones`,
`threshold_bars`, `threshold_beats`, `intervals`, …), and `source`.

### `rewards.yaml`

Bonuses subtracted from cost. Grouped `motion_types`, `cadential`, `thematic`, `independence`,
`compound_melody`. Each leaf has `description`, a `reward`, optional qualifiers (`per_suspension`,
`min_notes`), and `source`.

### `species_i.yaml`

Species-I countersubject rules, adapted from a `countercpsat` rules set. `consonance` lists
`perfect`/`imperfect` semitone classes; then four severity buckets — `hard_constraints`
(must satisfy, `scope`: first/last/interior/global), `firm_constraints` (`penalty`),
`soft_constraints` (`penalty`), `rhythm_constraints` (`penalty`/`max_proportion`) — each entry an
`{id, brief, …}`. IDs `ALL-03/08/09/10/11` appear in `relaxation_order.yaml`.

### `doubling.yaml`

Doubling preferences and ornament limits. `doubling.priority` (root, fifth, third — order),
`doubling.never_double` (leading_tone, chromatically_altered, seventh, any_tendency_tone);
`ornaments.max_per_phrase` (2), `ornaments.min_duration` (`"1/4"`).

### `metadata.yaml`

The rule-set manifest: `version`, `last_updated`, `sources` (the treatise list), and `files` (the
members of the reference set). Purely descriptive.
