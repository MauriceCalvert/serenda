# genres

One **genre preset** per file: `<genre>.yaml` is the point in the Occasion / Form / Idiom
space that `--genre <name>` selects (`genre_taxonomy.md` S3). The file is loaded by
`brief/brief_resolver_genre.py`, then every key in the brief (the `--` flags) is overlaid on
top, so a genre value is a *default the brief may override*. The result is validated and frozen
into the `ResolvedBrief` that drives the whole pipeline.

The optional `variants` mapping gives each public variant name complete inline `settings` or a `preset` reference to settings for the same Occasion. The `standard` entry points to the genre itself. A genre without this mapping has an implicit `standard` variant. Selection happens before Form, part count, and consort resolution. A recorded brief for inline settings keeps both the genre and variant. A referenced settings preset retains its existing stem for replay.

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

- `closing_episode_bars:` reserves a home-key closing episode from the nominal end of the final entry to the cadence. The walking episode composes around a stretto follower that is still sounding.
- `body_bars_range: [lo, hi]` -- the genre's AUTHORED body length, drawn by seed on the imitative Form's length route
  (`formal_planner._genre_length_bounds`), where no mined length exists: the duetto (44, 50). A genre with no entry takes its mined length or its Form's default; a genre that
  also sits in `GENRE_BARS_RANGE` is refused (one home per length).
- `voice_count_settings:` may supply the exposition, subject frame, register slice, episode patterns and device schedule for each admitted count. Brief values retain precedence.
- `duetto:` may carry only `deploy_exchange`, `deploy_mirror_stretto`, `pseudo_third_voice` and
  `implied_polyphony` (`brief_resolver._DUETTO_KEYS`).
- `surface:` may carry only the six families `register`, `rhythm`, `deployment`, `accompaniment`,
  `voicing` and `grip` (`surface/surface_recipe.py`, read off `SurfaceRecipe`).
- `canon:` refused unknown keys already (`canon/canon_spec.py`, and `canon_spec_time.py` for `solver:`).

## The keys

### Identity (the taxonomy triple)

- `occasion` — the social/functional occasion (`minuet`, `invention`, `prelude`, `canon`, …).
  Defaults to the genre stem when absent.
- `form` — **the composition model**, one of the registered set (`imitative`, `periodic`,
  `device_schedule`, `canon`, `canon_engine`, `prelude_arch`, `solo_line`, `phrase_exchange`, and the sectional
  Forms). Selects which model composes the body and which
  knobs below are live. Defaults to `imitative`. The retired spelling `composition_model:` is a
  hard error naming the fix.
- `idiom` — the surface idiom (`chordal`, `dialogue`, …). Optional; may be `None`. The schedule
  Forms (`device_schedule`, `prelude_arch`) admit **no** idiom (#0306) — they stamp the figure
  family per span themselves. Membership of `CONTINUOUS_FLOW_IDIOMS` is the default source for
  `continuous_flow` (below).

### Core structure (required, validated)

- `metre` — `[numerator, denominator]`, two ints; denominator in `{2, 4, 8}`. A numerator of 1
  is an anacrusis marker, never a metre. A Form that pins its own metre composes in it instead
  (`CompositionModel.pinned_metre`): the `solo_line` Form's `passage` engine takes the metre its FRAME
  draws (`frame.yaml`'s metre pool: 3/4 alone for the violin's V1, 3/4 and 4/4 for the cello's C1).
- `voice_count` — `1`, `2`, `3`, or `4`: the genre's FIXED count (its identity). The imitative planners
  self-limit to `{2, 3}`; only the bar-emergent Forms reach 4. `1` is the `solo_line` Form's (one sounding line
  carrying its own harmony, 2026-09-18); the Forms that need a partner keep their own floor. A brief restates
  it or omits it, never overrides it.
- `voice_counts` — instead of `voice_count` (exactly one of the two; KB3.4, nvoice_parts.md S2.5): the counts the
  genre ADMITS, a distinct ascending list; N is then the consort's part count, refused if not in the list. Such a
  genre writes its per-formation keys (`texture`, `register_slice`, `metre_exclude`) as maps keyed by formation,
  projected on the consort's (`brief/brief_formation_keys.py`). Shipped: the `prelude`, `[2, 3]` (keyboard_2 on
  `harpsichord` or a duo / one-player consort; KB3's keyboard_3 three-voice entries deleted 2026-10-07).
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
- `consort` — a `data/consorts/<name>` stem that binds the voices (the parts of its formation) to
  instruments; `instrumentation` is a retired knob: retired at K1, deleted at K12, refused even null
  (`_RETIRED_KNOBS`). Optional; absent composes on the
  default binding (`data/formations/_defaults.yaml`: the harpsichord, formation `keyboard_2`, two
  voices only). A keyboard consort seats every part on one body's hands, not as single-line voices.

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
  the `prelude`), the only one built. `fixed_leaping_bass` (the `praeludium`'s) was deleted with
  that genre on 2026-11-25. A PRESET per genre line,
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
  `\`, `.` and `..`). Shipped: `prelude` -> `runner_companions_2v` on its two-part formations and
  (KB3's `runner_companions_3v` on keyboard_3 deleted 2026-10-07) (a per-formation map, KB3.4; the preset must name the formation, its
  `handoffs.formations`), `prelude_arch` -> `arch_2v`; the values are
  `definitions.md` § *Texture Presets*.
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

Three genres stand on it. Two take the `passage` line engine: `violin_prelude` (V1 of
`docs/Tier3_Design/violin_prelude.md` S11, its four gate seeds pre-registered by S11.12) and `suite_solo` (the `cello_prelude` preset, C1 of
`docs/Tier3_Design/cello_prelude_passage.md`, its four gate seeds pre-registered by §7.13). The cello's first engine,
the weave, was deleted when the cello moved onto the passage engine (§5.5). The third, `chaconne`, takes the
`ground_line` engine: sixteen statements over an implied harmonic ground, planned from the slice `chaconne`
(`docs/Tier3_Design/chaconne/_readme.md` §8). It derives its harmony from its own slice and names no `walk_grammar`.

- `plan_models` — the SLICE the line engine plans from: its AUTHORED rule files under `data/grammars/<slice>/`,
  `frame.yaml` and `passages.yaml`, every value a record with witnesses from two pieces or a door tagged with its
  ruling. A key-free FRAME is drawn from them per seed and placed on the instrument
  (`solo_line_frame.drawn_frame` / `placed_frame`; `docs/Tier3_Design/violin_prelude.md` S11). Required by the
  engine, which refuses without it. A directory name, never a genre name in code (M010); the key keeps the name it
  had when it named the weave's model files.
- `line_engine` — the LINE ENGINE that plans and draws the line (`composition_model/solo_line_engines.py`:
  registry dispatch, A001). `passage` is both preludes': a frame of held passages and gestures drawn from the
  slice's rule files, placed on the instrument, the walk conditioned on what its surface can stand on, and each
  passage's figure re-fitted bar by bar (`solo_line_passage_engine.py`). Required by the Form, which
  refuses a missing or unknown name and lists the registered ones (L021: no default engine).
- `walk_grammar` — the directory under `data/grammars/` whose walk grammar (`walk_free.yaml`: the free
  moves and holds, and the applied-dominant shares) the harmonic walk follows. Its own key because a
  family may walk on another family's grammar while its plan stays its own
  (`docs/Tier3_Design/violin_prelude.md` S11.7): both preludes name the shared `bowed_prelude` slice
  (`docs/Tier3_Design/cello_prelude_passage.md` S5.3), PROVISIONAL for the violin (it carries no violin-mined
  number). Required by the passage engine, which refuses without it. One directory name, refused if it is a path
  (`brief/brief_slice.py`).
- The weave's hold dial, the genre key that named how many consecutive figure windows its line held its principal
  figure (#0513), is RETIRED with the weave: a genre file or a stale brief that still sets it is refused with the
  reason (`brief/brief_resolver_genre._RETIRED_KNOBS`). The passage engine holds each passage's figure by its
  frame's passages and reads no dial.
- `engrave_solo` — `true` engraves every voice on ONE staff whose clef the part's own register
  chooses (`output/staff_clef.py`: bass for a cello line, treble for a violin). Notation only.

### Phrase-exchange Form (`form: phrase_exchange`)

The `intrada` stands on it (`docs/Tier3_Design/intrada/_readme.md`): strains of a call, contrasting
replies and figures traded between four parts, each strain closed by a cadence held a semibreve in every part. The `voluntary` opens each strain with a solo trumpet call. The trumpet leads the development
with semiquaver flourishes over organ harmony. Brief manual-and-pedal replies answer it before the close. Its `fixed_home_key: D` matches the natural trumpet's harmonic series.

- `plan_models` — the SLICE the Form plans from, `data/grammars/<slice>/` holding `rhythm.yaml`, `phrases.yaml`,
  `form.yaml` and `departures.yaml` (`composition_model/phrase_exchange_rules.py`). Required. One directory name.
- The Form writes its own final close and appends none; `--bars` is refused, since the drawn strains set the length.
  At a duration target, a slice with `expansion` draws extra whole-bar phrases before the strain closes.
  It writes four parts (an upper, two inner, a foundation) and reads their roles from the consort's formation.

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
- `lead` — optional: the imitative lead policy's home (`docs/Tier3_Design/nvoice_parts.md` S4.1, S10.6 item
  119), the mapping `{strategy: round_robin | woven | rotation}`, exactly that key (`brief/brief_resolver_lead.py`):
  how the lead hands off across the rotating entries (`round_robin`: the lead cycle in order; `woven`: a
  seed-drawn order; `rotation`, since T1b.2: the longest-waiting part leads at each rotating entry, turns drawn
  from the FORMATION's `tenure` bound and every part guaranteed a two-bar turn -- refused on a formation that
  states no `tenure`, i.e. every shipped one but `trio_sonata`). Every imitative genre states
  `lead: {strategy: round_robin}`. The block is legal and
  validated on EVERY genre, never required on one Form or refused on another (the legality matrix composes a
  preset on another Form); absent, the strategy is `round_robin`. A brief's `lead_strategy` overrides it. The
  law, `turns.every_part`, the marks and the rest of the lead policy join the block at T1, with their readers.

### Key journey

- `development_journey_major` / `development_journey_minor` — a development route as a list of
  scale-degree labels (`[V, vi, ii]` / `[III, v, iv]`), read per mode. **Read only by `canon_engine`'s
  parked `key_plan: journey` path** (corrected 2026-09-15: this said the resolver reads them for every
  genre). The resolver hands the merged genre to the Form's `journey_labels`, and every other Form
  ignores these keys: `imitative` draws its route from the mined journey
  (`imitative/imitative_journey.py`), while `device_schedule` and `prelude_arch` return the tonic alone
  because their `plan_spine` owns the key journey. A `--key_journey` brief flag overrides.

### Cantus variation Form (`form: cantus_variation`) — the partite

- The genre sets a GIVEN tune: the brief must name `subject_library: imported` and `subject_stem`, and the
  tune's own `metre` and `subject_length_bars`; the Form refuses a drawn subject. The ladder of six
  variations is the Form's (`cantus_variation_rows.LADDER`); `tempo:` is pinned (100) for the finale's
  runs (docs/Tier3_Design/partite_genre.md S11).

### Canon Form (`form: canon`) — the lock

- `canon` — the mapping `{distance_bars, interval_semitones}` that *is* the canon:
  `comes(t) == dux(t - distance_bars) + interval_semitones`. `distance_bars` must equal the
  length of `ground`; `interval_semitones` must be a whole number of octaves.
- `ground` — the harmonic ground, one root degree per bar (`[1, 4, 5, 1]`), repeated. Its length
  sets the canon distance; it ends on the tonic.

## Also recognised

Refused, a retired knob (retired at the parts core's K1, deleted at K12, refused even null;
`brief_resolver_genre._RETIRED_KNOBS`): `instrumentation` -- name a `consort` instead.

Refused in a genre FILE (a brief key since the parts core's K10): `lead_strategy` -- state the genre's lead
policy as `lead: {strategy: ...}`. A brief may still set `lead_strategy` (every written `.brief` records it),
and it overrides the genre's block (`brief/brief_resolver_lead.py`).

Legal and read, but set by no shipped preset: `bass_drone`,
`final_family`, `tempo_term`, `title`, `figure_family` (an inert label since T10),
`engrave_metre`, `surface`, the `schedule_r` / `schedule_lambda` / `schedule_mold`
fine-tuning knobs, and `draw_chord_quality` (an imitative genre's grid draws its chord qualities from the
mined table, as the prelude's does; set by no preset until each genre's ear A/B is heard, #0384), and
`episode_sequences` (the woven fugue4 / trio / trio_sonata, 2026-10-03: every episode a sequence whose step is
drawn from that slice of `data/mined/nvoice/episode_sequences`, no two adjacent alike, the weave's march following
the planned roots, `src/planner/episode_sequence_draw.py`; absent, the parity march as before). `episode_idiom`
(design_fortspinnung.md S8.13; DARK since 2026-10-07: fugue4 and sinfonia carry it commented out, S8.13.15): a population of
`data/mined/nvoice/episode_idiom/episode_idiom.yaml`; naming one makes every planned episode WALK -- two parts play
sequenced runs of the certified complex over a constructed walking bass, in place of the march
(`src/weave/weave_walk_fill.py`); an episode it cannot fill refuses the subject. Absent, the march. Shipped presets also set keys this page does not detail -- `intricacy`,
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
(128812bf), and all eleven imitative and canon presets dropped the key. `instrumentation` (retired at
the parts core's K1) joined them at K12, when `ResolvedBrief.instrumentation` was deleted: refused even
null. A genre file or brief that still sets one fails at load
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
