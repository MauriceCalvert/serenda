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
- `models/` — model files, one per model piece, grouped in a directory a genre names with
  `plan_models:` (the same slice name picks its promoted grammar under `grammars/`). **No piece
  follows a model any more** (R10 retired ruling R4, `docs/Tier3_Design/cello_prelude_rules_layer.md`
  S12.1): the solo line's `weave` engine takes its metre, key itinerary, length, phases, pedals, apex
  and close from the promoted RULES, and reads a model file only for its SURFACE tables (`bass`,
  `top`, `clock`, `figure`, `weave`, the final chord's intervals, `block_tile_end`) -- the one file in
  the piece's own metre, chosen, not drawn (`cello_prelude/`: BWV 1007 in 4/4, BWV 1009 in 3/4).

### The grammar (how a body is built)

- `grammars/` — the **live** (promoted) grammars composition reads: the device-schedule stacks
  and cell vocabularies (`device_schedule/`), the solo cello prelude's walk / bass / line / style
  grammar (`cello_prelude/`, the slice a genre's `plan_models:` names; its walk grammar is the slice
  the genre's `walk_grammar:` names, the same one for the cello), and the shared
  length/close-shape data.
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
- `consorts/` — voice → instrument-group bindings for scoring and the render mix.
- `humanisation/` — the performance layer: metric weights, per-instrument physical profiles
  (`instruments/`) and render mix (`mix/`), style profiles (`styles/`), and per-synth render
  targets (`targets/`).
- `tuning/` — Scala temperament files (Werckmeister III, the audition tuning).

### Meta

- `lawcheck/` — configuration for the lawcheck tooling (recognised musical fields, R1 units).
- `selection/` — **which corpus movements a measurement reads, and by what criteria**: the pinned
  N-voice populations with the recipe that re-derives each, and the bar-role thresholds, selection
  families and named selections that judge a movement. Read by the S0 N-voice tools
  (`tools/nvoice_corpus.py` and its siblings), not by the composer. Adding a population, a selection
  or a voice count is an edit here rather than to code — which is the whole reason the folder exists.
- `anticopy/` — the anti-copy gate's hand-read LANDMARK table: where each cello prelude sounds its tonic, dominant,
  departure and region pedals, by frame role and key (`docs/Tier3_Design/cello_prelude_passage.md` §7.8). Read by
  `src/analysis/anticopy/` at a gate, never by the composer.

## Rebuilding

The `mined/` slices are produced whole by `tools\analyse.cmd` from the **main checkout** (the
corpus DBs are gitignored and live only there); see `mined/_readme.md`. Everything else here is
authored and edited in place.
