# episode

The **episode rhythm transforms and the beam-search solver's cost weights** — the two data
files `src/episode/` reads to build episode surface. `rhythm_transforms.yaml` is the closed
menu of ways one repetition of a figure may be re-rhythmed; `solver_config.yaml` is every
tuneable price the melodic beam-search pays. Both are validated defensively at load.

## `rhythm_transforms.yaml`

Loaded by `episode.rhythm_transform_load.load_transforms` into a list of frozen `TransformSpec`
(one per entry), selected per repetition by `rhythm_transform_select.select_transform` and
applied by `rhythm_transform_apply.apply_transform`. Top level is a single **required** key
`transforms`, a non-empty list. Each entry needs **all seven** keys (the loader asserts each):

- `name` — str. Unique transform name. `original` must exist (it is the mandatory rep-0 choice
  and the fallback). The selector special-cases `original`, `diminish_aggressive`, and
  `diminish_two` by name.
- `type` — str, closed set `{original, diminish, augment}` (`TransformSpec` asserts). `original`
  leaves durations unchanged (all positions knots); `diminish` subdivides each note per
  `subdivisions`; `augment` doubles every duration.
- `subdivisions` — list of ints, each `>= 1`. For a `diminish`, note `i` is split into
  `subdivisions[i]` parts (index beyond the list defaults to 1, i.e. no split). Ignored in
  effect by `original`/`augment`, but still parsed.
- `subdivision_pattern` — str, closed set `{equal, dotted, reverse_dotted}`. How a note is cut:
  `equal` into equal parts (a dotted value halves long-short per #0019, never two dotted
  halves), `dotted` into a 3:1 long-short pair, `reverse_dotted` into a 1:3 short-long pair.
  `dotted`/`reverse_dotted` require the subdivision count to be 2.
- `min_input_duration` — fraction string (e.g. `"1/8"`; must contain `/`). Notes shorter than
  this are left unsubdivided. Parsed to a `Fraction`, asserted `> 0`.
- `weight` — float, asserted `> 0`. **Deterministic tiebreak, not a probability**: after the
  selector's filters, `candidates.sort(key=(-weight, name))` and the top wins. Higher weight =
  preferred.
- `scope` — str, closed set `{any, short, extended}`. Gates the transform against the piece's
  length band: an `augment` is admitted only when `scope == "extended"` **and** the figure has
  `>= 4` repetitions. (The current `augment`/`augment_head` entries carry `scope: extended`;
  every other entry is `any`.) Before selection the episode planner also withholds every
  `type: augment` entry from a TWO-VOICE texture (`episode_planner_schedule.admitted_transforms`):
  there a certified carrier takes the repetition in one span and never sounds the augment it
  would be charged two for. The duetto is the only `extended` genre and is two-voice, so no
  shipped genre schedules augment.

Selection is a chain of deterministic filters, not a draw: rep 0 is always `original`; the
previous transform is excluded; `augment` is gated as above; `original` is dropped from later
reps; a tension preference narrows toward `diminish` (dense) or away from it (calm); the last
rep prefers `diminish_aggressive`/`diminish_two`; an optional complementary-density filter
prefers free positions that miss the other voice's onsets; then `weight` breaks the field, with
`original` as the ultimate fallback.

## `solver_config.yaml`

Loaded by `episode.solver_types_config.load_solver_config` into the frozen `SolverConfig`. Every
key below is **required** — the loader reads each by name with no `.get` default, so a missing
key raises. `SolverConfig` is the full tuneable-parameter set for the melodic beam search
(`solver_path.py`, `solver_costs_melodic.py`). Costs are added, rewards are negative.

### Interval stepping

- `step_costs` — list of 8 floats. Cost by melodic step size (index = semitones, `0`..`7`);
  index 1 (semitone) is cheapest at `0.0`, unison `15.0`, growing with the leap.
- `step_beyond_octave_base` / `step_beyond_octave_per` — float. Base + per-semitone surcharge
  for a leap wider than the octave.

### Motion between the two voices

- `contrary_bonus` (`-4.0`) / `oblique_bonus` (`0.0`) / `similar_penalty` (`2.5`) — reward/cost
  by relative motion type.
- `direct_perfect_cost` (`60.0`) — arriving at a perfect interval by similar motion.

### Melodic shape

- `leap_no_recovery` — leap not recovered by contrary step.
- `zigzag_cost`, `pitch_return_cost` — direction-thrash and pitch-circling prices.
- `run_penalty_per_step` / `run_penalty_threshold` — per-step cost once a same-direction run
  exceeds the threshold length.

### Dissonance and suspension

- `passing_tone_cost`, `half_resolved_cost`, `unresolved_dissonance_cost` — graded dissonance
  handling.
- `suspension_reward` (`-18.0`) — a prepared, step-resolving suspension.
- `suspension_zone_onset` (`0.5`) — phrase position at/after which the suspension license opens
  (pre-cadential zone).
- `suspension_chain_reward` (`-12.0`) — extra reward when a suspension's preparation is the
  previous resolution (the 7-6 chain shape).
- `accented_passing_cost`, `unprepared_strong_dissonance`, `moderate_beat_multiplier` —
  strong/moderate-beat dissonance prices.
- `tritone_surcharge` (`80.0`) — the **vertical** tritone clash between the two voices.
- `melodic_tritone_penalty` (**`0.0`**, inert) — an **exposed melodic** tritone within one line
  (#0062/#0063). Wired into both melodic-cost paths but left at 0 until sized by ear in the lab
  (no-default-without-audition).

### Spacing between the voices

- `spacing_critical`, `spacing_tight`, `ideal_spacing_low`, `ideal_spacing_high`, `spacing_wide`
  — int semitone thresholds bounding the ideal band.
- `cost_spacing_critical`, `cost_spacing_tight`, `cost_spacing_wide`, `cost_spacing_extreme` —
  float costs for landing in each out-of-ideal band.

### Vertical quality, leading tone, crossing

- `perfect_on_strong_cost`, `non_chord_tone_cost` — strong-beat perfect and non-chord-tone
  prices.
- `beat_octave_cost` (`90.0`) — W4: an octave/unison on two consecutive BEATS with a voice moving
  between them, charged by the joint pair solve only (`episode/solver_costs_beat.py`). Above a
  hidden octave (`direct_perfect_cost` 60.0), below an unprepared strong dissonance (120.0): the
  solver takes any consonant alternative first, and takes the octave rather than refuse. It prices
  the class the checker reports as the `beat_octaves` warning; it never vetoes.
- `leading_tone_bonus` (**`0.0`**, inert) — a negative reward for the solved voice landing on
  the leading-tone degree inside a functioning-dominant slot (#0046/#0047). Wired but 0 until
  auditioned; a negative value would pull toward the leading tone.
- `voice_crossing_base` / `voice_crossing_per_step` — base + per-semitone crossing cost.

### Cadence and figure pull

- `cadence_bonus` (`-2.5`) / `cadence_onset` (`0.65`) — reward for cadential motion in the
  pre-cadential zone (from phrase position `cadence_onset`).
- `contour_cost_per_step` — generic per-step pull toward the target contour.
- `figure_target_cost` (`5.0`) — per-step pull toward the selected diminution figure's path
  (a figure guides; counterpoint still rules).
- `anti_planing_pull` (`100.0`) — much stronger per-step pull toward an anti-planing inverted
  figure target, substituted when the follower would otherwise plane the leader's contour into
  organum (#0095). Inert wherever the selector sets no inverted target; still below the hard
  dissonance/parallel prices.

### Beam-search hard bounds

- `beam_width` (`500`) — int. Beam size.
- `max_run` (`6`), `max_stasis` (`1`), `max_spacing` (`21`) — int hard caps on run length,
  consecutive-repeat count, and voice spacing that prune the search outright.
