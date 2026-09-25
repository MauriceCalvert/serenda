# genres

One **genre preset** per file: `<genre>.yaml` is the point in the Occasion / Form / Idiom
space that `--genre <name>` selects (`genre_taxonomy.md` S3). The file is loaded by
`brief/brief_resolver_genre.py`, then every key in the brief (the `--` flags) is overlaid on
top, so a genre value is a *default the brief may override*. The result is validated and frozen
into the `ResolvedBrief` that drives the whole pipeline.

The **Form** (`form:`) chooses the composition model, and the model decides which keys are live:
the imitative Form reads the subject/answer geometry, the periodic and device_schedule Forms
supply inert defaults for those same keys. A key the active Form ignores is still parsed, so it
may be left at its neutral value or dropped.

The key set is **closed** (#0380): a key that no reader reads -- a misspelling, or a knob nothing is
wired to -- is refused at load, naming the file, the key and the legal set. The allowlist is
`src/brief/brief_keys.py`, one set per reader. A key read only off the brief (`genre`, `seed`,
`home_key`, `affect`, `key_journey`, `archetype`, `borrow_mine`, `subject_stem`, `tension_curve`)
belongs in a brief or on the command line and is refused in a genre file. The allowlist is per file
kind, not per Form: a key some Form reads is legal in every genre file, even where the active Form
ignores it.

The nested blocks are closed too (#0397), each by its own reader, and the refusal names the file, the
block, the key and the legal set:

- `duetto:` may carry only `deploy_exchange`, `deploy_mirror_stretto`, `pseudo_third_voice` and
  `implied_polyphony` (`brief_resolver._DUETTO_KEYS`).
- `surface:` may carry only the five families `register`, `rhythm`, `deployment`, `accompaniment` and
  `voicing` (`surface/surface_recipe.py`, read off `SurfaceRecipe`).
- `canon:` refused unknown keys already (`canon/canon_spec.py`, and `canon_spec_time.py` for `solver:`).

## The keys

### Identity (the taxonomy triple)

- `occasion` — the social/functional occasion (`minuet`, `invention`, `prelude`, `canon`, …).
  Defaults to the genre stem when absent.
- `form` — **the composition model**, one of the registered set (`imitative`, `periodic`,
  `device_schedule`, `canon`, `canon_engine`, `prelude_arch`, `solo_line`). Selects which model composes the body and which
  knobs below are live. Defaults to `imitative`. The retired spelling `composition_model:` is a
  hard error naming the fix.
- `idiom` — the surface idiom (`chordal`, `dialogue`, …). Optional; may be `None`. The schedule
  Forms (`device_schedule`, `prelude_arch`) admit **no** idiom (#0306) — they stamp the figure
  family per span themselves. Membership of `CONTINUOUS_FLOW_IDIOMS` is the default source for
  `continuous_flow` (below).

### Core structure (required, validated)

- `metre` — `[numerator, denominator]`, two ints; denominator in `{2, 4, 8}`. A numerator of 1
  is an anacrusis marker, never a metre. A Form that pins its own metre composes in it instead
  (`CompositionModel.pinned_metre`): the `solo_line` Form's `weave` engine draws it from the metres
  its promoted form rules attest (`solo_line_synth.synthesized_plan`), and its `passage` engine takes the
  metre its FRAME draws (`frame.yaml`'s metre pool, 3/4 alone in V1).
- `voice_count` — `1`, `2`, `3`, or `4`. The imitative planners self-limit to `{2, 3}`; only the
  bar-emergent Forms reach 4. `1` is the `solo_line` Form's (one sounding line carrying its own
  harmony, 2026-09-18); the Forms that need a partner keep their own floor.
- `harmonic_rhythm` — one of `bar`, `half_bar`, `beat`: how often the harmony may change.
- `scope` — one of `short`, `medium`, `extended`: the length band (truncates the key journey).
- `opening_octave` — the octave the opening material is seated in. Optional, default `4`.

### Performance (the sound of the realisation)

- `default_affect` — **required.** The named affect (`Freude`, `Klage`, `Zaertlichkeit`, …,
  from `data/rhetoric/affects/`) that sets mode brightness and, unless `tempo:` pins it, the
  tempo character. A `--affect` brief flag overrides it.
- `tempo` — explicit playback BPM (crotchet pulse). Optional and **sovereign** when present — a
  dance carries its notated speed. Absent, the BPM descends from the affect's tempo term × metre
  × grain.
- `base_subdivision` — that GRAIN: the piece's prevailing note value, as notes per whole note (`16` =
  semiquavers), which the tempo is counted in (`brief_resolver_tempo` -> `planner/tempo.py`) and, under
  `realizer: vm`, the mined figure currency is conditioned onto. Optional, default `16`. The violin
  prelude states it (its running semiquavers, violin_prelude.md S11.7); every other preset takes the
  default.
- `humanisation_intensity` — expressive intensity in `[0, 1]` (0 = mechanical, ~1 = blatant).
  Optional; the one performance knob.
- `consort` — a `data/consorts/<name>` stem that binds the voices to instruments (supersedes
  `instrumentation`). Optional; absent leaves the keyboard default. A keyboard consort (one
  polyphonic instrument, both hands) is not a single-line voice.

### Device-schedule Form (`form: device_schedule` / `prelude_arch`)

- `realizer` — which engine composes the body. `vm` is the only engine these Forms compose under
  since the budget figure engine was excised (T10); the default `legacy` is refused on them
  (`device_schedule_vm_route.render_one_span`, `prelude_arch`). Declaring `vm` also arms the
  unmined-genre refusal at brief resolution (#0292).
- `schedule_type` — the corpus slice whose mined grammar and cell vocabulary the schedule walks
  (`preludes`, `motion_preludes`, `inventions`). Default `""`.
- `cell_source` — where the invariant cell comes from: `mined` (drawn per seed from the slice's
  mined cell vocabulary). Default `mined`. The `subject_generator` source (the kopfmotiv search)
  was retired with its engine, and the device_schedule cell draw refuses it
  (`device_schedule_cells`).
- `cell_kind` — `figure` (a bar-dividing tiled statement) or `subject` (a fugal head). Default
  `figure`.
- `contract` — the two-voice CONTRACT the piece holds for its whole length, one of the built
  set in `common/constants_two_voice_contract.py`: `swap_dialogue` (the carrier-swap dialogue,
  the `prelude`) or `fixed_leaping_bass` (one running line over a bass that strikes a chord tone
  per beat by leap, never taking the figure — the `toccata_prelude`). A PRESET per genre line,
  never a drawn rate (`prelude_break_plan.md` B1, operator decision 1). Defaults to the swap
  dialogue; the shipped presets name it explicitly, `prelude_arch` included (RQ8, ruled 2026-09-23:
  its SPIN hands the figure between the hands, and its `texture:` is checked against a stated
  contract, not a silent default). `interlocked_bass_engine` is in the alphabet and refused: its line
  (`pedal_prelude`, step B1b) was built and retired by the operator's ear on 2026-09-16.
- `texture` — the genre's TEXTURE PRESET (`prelude_voices.md` S4.3): ONE file stem under
  `data/grammars/device_schedule/textures/` (`planner/texture_preset_load.py`), naming the texture's
  tenure law and where its population, device table and holder weights live. **Required** on a
  spun-path Form (`device_schedule`, `prelude_arch`) at any voice count, and **refused** on every other
  Form -- keyed on the Form's `CompositionModel.requires_texture`, never on a genre name (M010). The
  preset must agree with this file on what the file already decides, its `voice_count` and its
  `contract`; either mismatch is refused at resolve, naming the preset (`brief/brief_resolver_texture.py`).
  Each Form then asserts the preset's tenure law is the one it runs (`period_pair` on device_schedule,
  `even_split` on prelude_arch). One file name, never a path (`brief_slice.slice_name` refuses `/`,
  `\`, `.` and `..`). Shipped: `prelude` -> `runner_companions_2v`, `toccata_prelude` ->
  `leaping_bass_2v`, `prelude_arch` -> `arch_2v`; the values are `definitions.md` § *Texture Presets*.
- `continuous_flow` — `true` inserts **no** interior cadence (a running surface spins straight
  through every key arrival; only the final PAC closes hard). Optional; defaults from whether
  `idiom` is a continuous-flow idiom.
- `carry_interior_cadence` — the other answer for a running surface (#0490, operator ruling
  2026-09-19 by ear): KEEP the interior arrivals and draw each as `comma_corrente` instead of the
  `comma` stamp. The stamp puts both voices on the same two long notes, which mid-flow is a
  homophonic block — "the motor should THIN, not HALT". The running comma states the cadence in the
  BASS (the comma's clausula note for note, so the declared harmonic rhythm is unchanged, #0393)
  and lets the SOPRANO descend into the arrival in quavers. Optional, defaults `false`, so a genre
  without it is byte-identical. Set it with `continuous_flow: false`, never instead of it: on its
  own it does nothing, because a continuous genre plans no interior cadence to carry. The invention
  is the first genre to take both.

### Solo-line Form (`form: solo_line`)

Two genres stand on it, one per line engine: `cello_prelude` (`weave`) and `violin_prelude` (`passage`, V1 of
`docs/Tier3_Design/violin_prelude.md` S11, its four gate seeds pre-registered by S11.12).

- `plan_models` — the corpus SLICE the line engine plans from: its promoted grammar under
  `data/grammars/<slice>/` and, for the weave, its model files under `data/models/<slice>/`. **No
  model piece is drawn** (R10 retired ruling R4; `docs/Tier3_Design/cello_prelude_rules_layer.md`
  S12.1). On the `weave` engine the architecture is the RULES': the metre and the key itinerary are
  synthesised from the promoted form rules (`solo_line_synth.synthesized_plan`; the itinerary is the key
  journey, so `scope` does not truncate it and a brief `--key_journey` is refused at plan time), the
  length is the sum of the phases of a FORM ARCHETYPE drawn from `archetypes.yaml`
  (`solo_line_rules_draw.drawn_form`), and phases, key regions, pedals, apex, close and harmonic devices
  are assembled by `solo_line_rules_plan`. Only the SURFACE tables (`bass`, `top`, `clock`, `figure`,
  `weave`, the final chord's intervals, `block_tile_end`) are still read from a model file: the ONE in
  the piece's own metre, chosen, not drawn (`solo_line_rules_draw._surface`, rules layer S6.4).
  On the `passage` engine the slice holds AUTHORED rule files, `frame.yaml` and `passages.yaml`, every value
  a record with witnesses from two pieces or a door tagged with its ruling: a key-free FRAME is drawn from them per seed
  and placed on the instrument (`solo_line_frame.drawn_frame` / `placed_frame`), and no models directory is
  read (`docs/Tier3_Design/violin_prelude.md` S11). Required by both engines, each refusing without it. A
  directory name, never a genre name in code (M010).
- `line_engine` — the LINE ENGINE that plans and draws the line (`composition_model/solo_line_engines.py`:
  registry dispatch, A001). `weave` is the cello's: the rules' drawn form, Bach's walk conditioned on
  it, a bass and a top anchor per bar and the woven surface between them. `passage` is the violin
  prelude's (V1): a frame of held passages and gestures drawn from the slice's rule files, placed on the
  instrument, the walk conditioned on what its surface can stand on, and each passage's figure re-fitted
  bar by bar (`solo_line_passage_engine.py`). Required by the Form, which
  refuses a missing or unknown name and lists the registered ones (L021: no default engine).
- `walk_grammar` — the directory under `data/grammars/` whose walk grammar (`walk_free.yaml`: the free
  moves and holds, and the applied-dominant shares) the harmonic walk follows. Its own key because a
  family may walk on another family's grammar while its plan stays its own
  (`docs/Tier3_Design/violin_prelude.md` S11.7): both preludes name the shared `bowed_prelude` slice
  (`docs/Tier3_Design/cello_prelude_passage.md` S5.3), PROVISIONAL for the violin (it carries no violin-mined
  number). Required by both engines, each refusing without it. One directory name, refused if it is a path
  (`brief/brief_slice.py`).
- `figure_hold_windows` — how many consecutive FIGURE WINDOWS the line holds its principal figure
  (finding #0513; **the operator's dial**, ruling 2026-09-21: *"leave the hold length as a dial"*).
  Bach's commonest window shape runs in stretches of mean 5.33 / 5.78 / 6.29 windows and covers one
  window in five; a surface that drew every window afresh covered 0.024 in runs of ONE, which blind
  Bob heard as *"there is no figure"*. The COVERAGE those stretches take is the family's 0.200 and is
  not a knob (`composition_model/solo_line_weave_figure.py`); this is the LENGTH, so the hold can be
  lengthened after hearing it without a re-mine. Required by the weave engine, which refuses without it;
  the passage engine holds its figures by its frame's passages, reads no dial, and its genre declares none.
- `engrave_solo` — `true` engraves every voice on ONE staff whose clef the part's own register
  chooses (`output/staff_clef.py`: bass for a cello line, treble for a violin). Notation only.

### Imitative Form (`form: imitative`) — the subject/answer geometry

All required by the imitative model; the other Forms supply inert defaults, so a non-imitative
genre may omit them.

- `subject_length_bars` — length of the generated subject, a positive integer of bars.
- `subject_length_source` — optional; a `data/mined/<slice>` folder whose `subject_length.yaml` the seed draws
  the length from (`brief_resolver_subject_length`, #0468). A brief that states `subject_length_bars` pins it.
- `inversion_distances` — list of inversion steps (values in the valid step set); length must be
  `voice_count - 1`.
- `stretto` — `none`, `optional`, `expected`, or `required`.
- `opening_degree` — the subject's opening scale degree, `1` or `5`.
- `archetype_bias` — non-empty list of subject archetypes (`scalar`, `sequence`, `triadic`,
  `compound`, …); the seed draws one unless `--archetype` pins it.
- `answer_interval` — the answer's transposition in semitones (default `5`); `5` gives a real
  tonic→dominant exposition pair, otherwise a tonic→tonic pair.
- `exordium` — the exposition recipe stem in `data/exordia/` (default `standard_exposition`).
  Never loaded on a Form that opens cold.
- `subject_modulates` — `true` builds a reversed answer key-path. Default `false`.

### Key journey

- `development_journey_major` / `development_journey_minor` — a development route as a list of
  scale-degree labels (`[V, vi, ii]` / `[III, v, iv]`), read per mode. **Read only by `canon_engine`'s
  parked `key_plan: journey` path** (corrected 2026-09-15: this said the resolver reads them for every
  genre). The resolver hands the merged genre to the Form's `journey_labels`, and every other Form
  ignores these keys: `imitative` draws its route from the mined journey
  (`imitative/imitative_journey.py`), while `device_schedule` and `prelude_arch` return the tonic alone
  because their `plan_spine` owns the key journey. A `--key_journey` brief flag overrides.

### Canon Form (`form: canon`) — the lock

- `canon` — the mapping `{distance_bars, interval_semitones}` that *is* the canon:
  `comes(t) == dux(t - distance_bars) + interval_semitones`. `distance_bars` must equal the
  length of `ground`; `interval_semitones` must be a whole number of octaves.
- `ground` — the harmonic ground, one root degree per bar (`[1, 4, 5, 1]`), repeated. Its length
  sets the canon distance; it ends on the tonic.

## Also recognised

Legal and read, but set by no shipped preset: `lead_strategy`, `instrumentation`, `bass_drone`,
`final_family`, `tempo_term`, `title`, `figure_family` (an inert label since T10),
`engrave_metre`, `surface`, the `schedule_r` / `schedule_lambda` / `schedule_mold`
fine-tuning knobs, and `draw_chord_quality` (an imitative genre's grid draws its chord qualities from the
mined table, as the prelude's does; set by no preset until each genre's ear A/B is heard, #0384). Shipped presets also set keys this page does not detail -- `intricacy`,
`subject_rhythm_source`, `confirm_key_seams`, `register_slice`, `body_max_root_run`, `metre_exclude`,
`invertible` and the `duetto:` block; `src/brief/brief_keys.py` names the reader of each. Add a key
only with a source-checked reason, and add it to its reader's set in `brief_keys.py` or the load
refuses it. Every value is validated against a closed set or a registry, and an unknown value fails at
resolve time (while the operator is reading the genre file), not eleven phases later.

**Retired, and refused:** `figure_trading`, `harmonic_shape` and `da_capo` were deleted 2026-09-15
with the Forms that read them, and `bass_idiom` with the spun_thread renderer. `name` was retired the
same day (#0380, operator ruling): nothing read it, because the preset file's stem is the genre's
identity. `codetta` (`none` / `optional` / `required`) followed the same day (#0375, operator ruling):
the imitative Form validated it, but nothing had read it since the kopfmotiv engine's deletion
(128812bf), and all eleven imitative and canon presets dropped the key. A genre file or brief that
still sets one fails at load
(`brief_resolver_genre._RETIRED_KNOBS`, which names where each capability went, or why it went). These, the retired
`composition_model:` field and a `borrow_mine` declared in a genre file are refused by name before
the #0380 allowlist, so each reports its own fix rather than an unknown key.

## `device_grammar:` and `schedule_type:` are two keys, deliberately

Both name a promoted device grammar under `data/grammars/device_schedule/<slice>.yaml`, and they
must stay apart.

- **`schedule_type:`** is the device-schedule FORM's own slice -- the prelude family's. It also
  keys the composing-metre draw (`brief_resolver_metre` reads `mined_metres(schedule_type)`) and
  the mined gate (`brief_mined_gate`).
- **`device_grammar:`** is the grammar an IMITATIVE genre's development WALKS (fingerprints W1):
  the walk cuts the development into a ground block and its panels, and the ground's trade cells
  draw their link lengths from the same slice's `data/mined/<slice>/entry_spacing.yaml`.

Giving the invention `schedule_type: inventions` to save a key would route its metre through the
inventions cell pool -- collateral in a subsystem the ruling never named. The invention, duetto
and sinfonia all declare `device_grammar: inventions`; the duetto's and sinfonia's are EXPLICIT
PROXIES (ruling 2026-09-18) until their own grammars are promoted, named rather than defaulted so
the line to change is visible. A genre on the imitative Form that declares none is REFUSED at
plan time (L021: no default slice).

## `cadence_vocabulary:` -- which table grades a key seam

`confirm_key_seams: true` voices each interior key arrival with an elided applied-dominant pivot.
**`cadence_vocabulary:`** names the corpus slice whose `data/mined/<slice>/interior_cadence.yaml`
GRADES that pivot (fingerprints W3, `planner/seam_grade_draw.py`): one draw per interior arrival,
from the table's `cleaned.by_station` row for the journey station the arrival sits at, mapped to
`light` / `approach` / `dwell` / `deceptive` (PAC -> approach; IAC and plagal -> light; HC and
Phrygian -> dwell; an empty station takes the `light` floor). One folder name, never a path
(`brief_slice.slice_name` refuses `/`, `\`, `.` and `..`).

A genre grades from its OWN slice where that slice's evidence suffices, and otherwise borrows the
`inventions` table as a proxy DECLARED in its genre file (charter `algorithmic_fingerprints.md`
S5.1 item 8). "Suffices" is the bound the loader enforces: no single work holds more than half of
the table's cleaned rows, because what corrupts a categorical mix is one piece dominating it. The
invention declares `inventions` (BWV 781 holds 2 of 9) and the sinfonia `sinfonias` (BWV 796 and
797 hold 4 of 19 each); the duetto declares `inventions` as a proxy, because BWV 803 holds 17 of
the duetti's 25 rows and the loader refuses that table. An imitative genre that sets
`confirm_key_seams` and declares none is REFUSED at the draw (L021: no default slice). The preludes
do not read this key yet (their seams are the prelude arm's, still to build).
