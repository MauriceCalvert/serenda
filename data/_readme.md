# data

The engine's **data home** — every grammar, rule set, template, and calibration the composer,
scorer, and publisher read at run time, kept out of the code so a musical decision is a YAML
change, not an edit. "Decent baroque is mined grammar spun through an authored form, never a
template" (way_of_working.md): the mined material lives under `mined/`, the authored forms and
rule sets around it. Each folder holds one **kind** of data and carries its own `_readme.md`
describing its keys.

Nothing here is auto-loaded — a loader reads a folder when the work touches it. Values are
untrusted external data: loaders validate against closed sets or a registry and throw on any
doubt (CLAUDE.md coding rules).

## The kinds

### What to compose

- `genres/` — one preset per `--genre`: the Occasion / Form / Idiom point and its knobs. The
  entry point that selects everything below.
- `taxonomy/` — the legality matrix (which Forms/Idioms each occasion admits) and the suite
  sets.

### The grammar (how a body is built)

- `grammars/` — the **live** grammars composition reads: the promoted device-schedule stacks and
  cell vocabularies (`device_schedule/`), the two solo preludes' AUTHORED frame and passage rules
  (`cello_prelude/`, `violin_prelude/`: the slice a genre's `plan_models:` names), the harmonic walk both
  preludes follow (`bowed_prelude/`, promoted: the slice their `walk_grammar:` names), and the shared
  length/close-shape data. The weave's model files (`models/`) left with it
  (`docs/Tier3_Design/cello_prelude_passage.md` §5.5).
- `mined/` — the analysis pipeline's output, one folder per corpus **slice**: the mined
  device-schedule grammar, figure recipes, and cell vocabulary a slice speaks, plus the digests
  that produced them. Promotion into `grammars/` is a separate, deliberate act. `_corpus/` holds
  the cross-slice mined data.
- `figuration/` — diminution figures (the note-by-note elaboration vocabulary), one per
  melodic interval-transition.
- `exordia/` — the imitative exposition recipes (subject/answer/counter-subject entry events).
- `treatments/` — the contrapuntal treatments (inversion, augmentation, …) applied to subjects.
- `subject_gestures/` — the head-motif (kopfmotiv) gesture vocabulary the subject generator draws from.
- `mined_subjects/` — hand/tool-authored subject `.note` files (gesture material; `.note`
  grammar in `samples/README.md`).

### Harmony, cadence, counterpoint

- `harmony/` — harmonic function definitions.
- `cadences/` — the cadence policy (slot → type → template selection) and the clausula templates.
- `rules/` — the counterpoint / species-solver rule sets and cost weights.
- `episode/` — the episode rhythm transforms and the solver's beam/cost config.

### Affect and expression

- `rhetoric/` — the named affects (`affects/`), the kopfmotiv rhythm templates, and the
  tension curves.

### Sound (scoring, render, tuning)

- `instruments/` — per-instrument physical definitions (compass, playability, registration).
- `consorts/` — voice → instrument-group bindings for scoring and the render mix; each names its `formation:`.
- `formations/` — the ensemble classes read as players: parts, bodies, homes, presence (docs/Tier3_Design/
  nvoice_parts.md §2; its `_readme.md`).
- `seat_targets/` — a Form's root-anchor seat targets by owner selector and its principal lift, named by the
  spun texture presets, the chromatic probe and the periodic gait (`gait.gait_parts.SEAT_TARGETS`)
  (nvoice_parts.md §3.3; its `_readme.md`).
- `humanisation/` — the performance layer: metric weights, per-instrument physical profiles
  (`instruments/`) and render mix (`mix/`), style profiles (`styles/`), and per-synth render
  targets (`targets/`).
- `tuning/` — Scala temperament files (Werckmeister III, the audition tuning).

### Meta

- `lawcheck/` — configuration for the lawcheck tooling (recognised musical fields, R1 units).
- `selection/` — **which corpus movements a measurement reads, and by what criteria**: the pinned
  N-voice populations with the recipe that re-derives each, and the bar-role thresholds, selection
  families and named selections that judge a movement. Read by the S0 N-voice tools
  (`tools/research/nvoice_corpus.py` and its siblings), not by the composer. Adding a population, a selection
  or a voice count is an edit here rather than to code — which is the whole reason the folder exists.
- `anticopy/` — the anti-copy gate's hand-read LANDMARK table: where each cello prelude sounds its tonic, dominant,
  departure and region pedals, by frame role and key (`docs/Tier3_Design/cello_prelude_passage.md` §7.8). Read by
  `src/analysis/anticopy/` at a gate, never by the composer.

## Rebuilding

The `mined/` slices are produced whole by `tools\analyse.cmd` from the **main checkout** (the
corpus DBs are gitignored and live only there); see `mined/_readme.md`. Everything else here is
authored and edited in place.
