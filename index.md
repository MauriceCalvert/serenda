# YAML index — every data file, its purpose, its consumers

Snapshot 2026-06-11 (v1.3 close / fourth listening). Status legend:

- **LIVE** — read by the pipeline on every compose.
- **SELECTABLE** — loaded by name when a brief/genre/knob chooses it.
- **UNWIRED** — real musical data with NO consumer yet (roadmap).
- **LEGACY** — POC-era files nothing reads; candidates for archiving.

Re-derive consumers with: grep each filename (and its loader
directory constant) across `src/`, `tools/`, `tests/`. Comment-only
mentions do not count as consumers.

## data/figuration — the Quantz/CPE Bach diminution vocabulary (LIVE since v1.4)

| file | what it is | consumers |
|---|---|---|
| `diminutions.yaml` | The "28K table": 68 interval-indexed melodic figures from Quantz (1752) / CPE Bach (1753), ~17 attributes each (contour, arrival, density, cadential_safe, minor_safe, requires_leading_tone, weight). Monolith superseded by the per-interval split below; kept as the single-file reference. | none (reference only; the split is the loaded form) |
| `diminutions/*.yaml` (15 files, unison..octave up/down) | The same table split per interval delta — what the figure-selection stage loads. | **figure_select.py -> episode solver target track (v1.4 Phase F)** — LIVE |
| `bass_diminutions.yaml` | The bass-voice counterpart: walking/cadential bass figures with fixed durations. Multi-note figures serve the lower voice's knot gaps (duration match ranks them up); single-note sustain figures have no gap to shape and are skipped by the loader. | **figure_select.py (bass table, voice 1)** — LIVE |

## data/rhetoric

| file | what it is | consumers | status |
|---|---|---|---|
| `tension_curves.yaml` | Named piecewise-linear dramaturgic curves (arch, episodic, ...); ruling 4 maps affects to defaults. | arc_planner, formal_planner, lab | LIVE |
| `km_rhythm_templates.yaml` | Curated kopfmotiv rhythm patterns per rhythmic archetype; feeds subject generation. (All start on the downbeat; v1.2 realised the anacrusis at placement instead.) | rhythm_enum (sg) | LIVE |
| `affects/*.yaml` (8) | Affect definitions: mode, key set, interval vocabulary, contour, default tension curve, notes-per-bar. Freude + Klage exercised by the current briefs; the other six are reachable the moment a brief names them. | brief_resolver, driver (default curve) | LIVE (2) / SELECTABLE (6) |

## data/rules

| file | what it is | consumers | status |
|---|---|---|---|
| `sg_tunables.yaml` | Subject-generator calibration migrated from Python literals (lab session, 2026-06-11): objective weights incl. LEAP_BONUS/step bias, km thresholds, span caps, scorer vectors. The knob surface for the leap-diet conversation. | sg_constants, subject_scorer, lab | LIVE |
| `cs_weights.yaml` | CS suspension objective weights (#0003 wire-but-zeroed; moved off zero in v1.2: chain 60 / individual 40). | countersubject | LIVE |
| `counterpoint_rules.yaml` | POC-era counterpoint rule table. | none | LEGACY |
| `hard_constraints.yaml`, `soft_constraints.yaml`, `rewards.yaml` | POC-era solver constraint/reward tables (predate the CP-SAT generator and the episode solver, which carry their own configs). | none | LEGACY |
| `relaxation_order.yaml` | R014 relaxation hierarchy as data — ironically exactly what finding #0001 asks the GENERATOR to load instead of its hardcoded order; the file exists but nothing reads it. | none | LEGACY (candidate for #0001) |
| `intervals.yaml`, `doubling.yaml`, `species_i.yaml`, `metadata.yaml` | POC-era interval/doubling/species tables and a metadata stub. | none | LEGACY |

## data/episode

| file | what it is | consumers | status |
|---|---|---|---|
| `solver_config.yaml` | All episode-solver costs/limits: step costs, dissonance treatment, suspension reward + zone + chain reward (v1.3), spacing, beam width. | episode_solver, lab | LIVE |
| `rhythm_transforms.yaml` | The mechanical duration transforms (original/diminish/dotted/augment) the renderer schedules per repetition — the system the diminution TABLE would supersede/feed (see #0019 for the dotted-snap defect). | rhythm_transform | LIVE |

## data/harmony

| file | what it is | consumers | status |
|---|---|---|---|
| `functions.yaml` | Root degree -> (numeral, function T/PD/D) per mode; the HarmonicGrid's rule table (v1.2). | harmonic_planner | LIVE |

## data/cadences

| file | what it is | consumers | status |
|---|---|---|---|
| `templates.yaml` | Cadence stamp formulas per metre (half_cadence, cadenza_composta/doppia/trillata): degree+duration lines for both voices. Trillata bass repaired 2026-06-12 (finding #0022: internal parallel fifths by construction). | cadence_renderer, cadence_planner via formal_planner, constants | LIVE |

## data/genres

| file | what it is | consumers | status |
|---|---|---|---|
| `invention.genre.yaml` | Invention genre defaults: metre, subject length, journeys per mode, anacrusis (v1.2), archetype bias, instrument profile. | brief_resolver (by `{genre}.genre.yaml`) | LIVE |
| `fugue_2.genre.yaml` | Fugue a 2 genre defaults (3-bar subjects, answer at the 5th, stretto required, 4-station journeys). Composes since v1.3 N5 (#0016). | brief_resolver | SELECTABLE |

## data/exordia

| file | what it is | consumers | status |
|---|---|---|---|
| `standard_exposition.yaml` | Default exposition recipe (subject, answer, CS scheduling as symbolic events). | exordium_recipe.load_recipe | LIVE |
| `stretto_exposition.yaml`, `inverted_answer.yaml` | Alternative exposition recipes; reachable via a brief `exordium:` field or the frozen tier-2 seed knob (SEED_FORM_VARIES_EXORDIUM). | load_recipe (by name) | SELECTABLE |

## data/instruments

| file | what it is | consumers | status |
|---|---|---|---|
| `harpsichord.yaml` | Two-hand actuator model (ranges, reach); the v1 scoring source and the checker's default range. #0018 proposes adding a `tessitura_high` planning ceiling here. | driver.harpsichord_scoring, constants | LIVE |
| `piano/violin/flute/recorders (7)` | Instrument models awaiting a scoring path; the driver hardwires harpsichord per v1_plan ruling 2. | none | SELECTABLE-in-principle, currently unused |

## data/subject_gestures

| file | what it is | consumers | status |
|---|---|---|---|
| `head_gestures.yaml` | 23 curated opening gestures (shape + rhythm coupled). Phase S S1 (v1.5 N7): instantiated as kopfmotiv candidate seeds through the v8 gates when `gesture_pool_bias` (sg_tunables) is non-zero; at the default 0 nothing reads it at compose time. | subject_generator/gestures.py -> kopfmotiv search (wire-but-zeroed), lab | WIRED-BUT-ZEROED |
| `kadenz_formulas.yaml`, `tail_cells.yaml` | Pre-CP-SAT continuation/close vocabulary; Phase S stages S2/S3 (only if S1 survives the operator's ear). | none | LEGACY (S2/S3 candidates) |

## data/treatments

| file | what it is | consumers | status |
|---|---|---|---|
| `treatments.yaml` | Treatment parameter table (sources, transforms, pedal types, interdictions). Wired v1.4 M7 (OD-6): common/treatment_table.py loads it with _default inheritance; entry_renderer reads the fragmentation head size and follower delay, episode_renderer's pedal realisation reads pedal_type. The POC-era entries the v1 pipeline never reaches (schema, dialogue, bar_treatments, ...) stay data-complete for future consumers. | common/treatment_table.py -> entry_renderer, episode_renderer | LIVE |

## Outside data/

| file | what it is | consumers | status |
|---|---|---|---|
| `briefs/v1_freude_c.yaml` | The C major calibration brief (seeds 42/7/13 in batches). | compose_cli (operator-invoked) | LIVE |
| `briefs/v1_2_klage_am.yaml` | The A minor calibration brief (seeds 99/2026). | compose_cli | LIVE |
| `tools/lab/manifest.yaml` | The lab's curated knob manifest (other session's domain — not touched by pipeline work). | lab_core | LIVE (lab) |
| `docs/Tier6_Reference/andante/**` | Frozen Andante salvage (archetypes, figurations, energy, arcs, cpe_bach_rules, ...). Reference only; the diminution table was already ported (extended) into data/figuration. See its README before mining. | none by design | FROZEN REFERENCE |

## The headline gaps

1. (closed, v1.4 Phase F) `data/figuration/` is wired:
   figure_select.py turns the per-interval tables into solver target
   tracks for both voices; `figure_target_cost` in
   data/episode/solver_config.yaml and the table weights are the
   calibration surface (lab auto-scans them). The census effect is
   bounded by grid freedom — most knot gaps are short — so the leap
   diet's main lever remains the subject weights (OD-2).
2. (closed, v1.4 M7) `treatments.yaml` is wired:
   common/treatment_table.py feeds the fragmentation head size,
   follower delay and pedal type to the renderers; the duplicated
   literals are gone (L017).
3. (closed, v1.4 M2) `relaxation_order.yaml` is loaded and asserted
   against R014 at sg_constants import (#0001).
4. Six affects, two exposition recipes and seven instruments are
   data-complete but have never been heard.
