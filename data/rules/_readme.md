# rules

The runtime settings here are `sg_tunables.yaml` for the subject extractor and `relaxation_order.yaml` for the R014 hierarchy. The other files document the historical rule catalogue. `cs_weights.yaml` belonged to the retired countersubject generator. The current DCP solver gets its hard set and objective from the counterpoint package and its design.

The deprecated `counterpoint_rules.yaml` is a tombstone — a comment pointing at the split files,
"Do not add content here. Do not import this file."

## Wired files

### `sg_tunables.yaml` — subject-generator calibration

Loaded at import by `src/theory/sg_constants.py` (`tunable_float`, which asserts the key and its type); the R014
guard (`assert_r014_ordering`) refuses any key that names a never-relax class. **Editing a value changes output.**
Every key must have a reader:

- `subject_long_note_fraction_max` (0.6) — the rhythm gate: a subject whose quarter-or-longer notes exceed this
  fraction is plodding (corpus p90). Read by the corpus subject extractor (`corpus.tools.subject_extract.reject`).

*(Removed 2026-09-17, by audit: the 17 other keys had no reader but their own `sg_constants` export and a load-time
invariant, the kopfmotiv / continuation / countersubject engine that consumed them having been deleted @`128812bf`
(2026-08-19) — `kopfmotiv_span_fugue`, `kopfmotiv_span_inv`, `subject_max_span_diatonic`, `cs_max_descent_diatonic`,
`tonic_max_recurrence`, `km_tonic_max_count`, `km_min_characteristic_leaps`, `km_leap_floor_diatonic`,
`phase3_subject_cap`, `figure_weight`, `ascending_bonus`, `span_bonus`, `leap_bonus`, `span_excess_penalty`,
`span_soft_limit`, `stepwise_weight`, `contrary_motion_bonus` — with the invariant that guarded only them,
`assert_knob_invariants`. Earlier the same day: `line_span_soft_target`, `line_span_excess_penalty`,
`line_span_safety_ceiling`, replaced by the countersubject span law — `counterpoint.span_draw`,
`docs/Tier3_Design/counterpoint_solver_legal_set.md` §20. `gesture_pool_bias` retired with the kopfmotiv engine,
2026-08-19. The live subject composer's compass is `counterpoint.gesture_legal.AMBITUS_CAP_ST`.)*

### `cs_weights.yaml` — historical countersubject weights

The retired countersubject generator used these weights to rank suspensions and strong-beat dissonance. The file records that experiment. DCP uses the current counterpoint objective.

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
