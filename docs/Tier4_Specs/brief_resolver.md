# Spec: brief_resolver.py

**Responsibility:** Load a genre YAML file and an affect YAML file, overlay
the caller's brief dict, run the nine-step dependency chain from
subject_architecture.md §9 (superseded as an implementation reference; see its banner), and return a fully-resolved `ResolvedBrief`.
This is the entry point for every subject generation run.

**File:** `src/brief/brief_resolver.py` (the `resolve` entry point), with its
steps split into sibling modules of `src/brief/`: `brief_resolver_genre.py`
(genre load and overlay), `brief_resolver_affect.py` (affect),
`brief_resolver_journey.py` (home key, exordium, key paths, archetype),
`brief_resolver_metre.py`, `brief_resolver_subject_length.py`, and others
(`brief_resolver_*.py`, `brief_keys.py`, `brief_slice.py`).
**Data:**
- `data/genres/<name>.yaml`
- `data/rhetoric/affects/<name>.yaml`

---

## Constants

```python
DEFAULT_SEED: int = 42                                                      # brief_resolver_journey.py

VALID_STRETTO:         frozenset[str] = frozenset({"none","optional","required"})  # common/constants_figuration.py
VALID_HARMONIC_RHYTHM: frozenset[str] = frozenset({"bar","half_bar","beat"})       # brief_resolver_genre.py
VALID_SCOPE:           frozenset[str] = frozenset({"short","medium","extended"})   # brief_resolver_genre.py
# VALID_CODETTA retired 2026-09-15 with the `codetta` knob (#0375); the key is refused at load.
VALID_ARCHETYPES:      frozenset[str] = frozenset({"scalar","triadic","chromatic","compound","sequence"})  # common/constants_figuration.py
# VALID_CHROMATICISM and VALID_CONTOURS retired 2026-09-21 with the `interval_vocabulary:` block
# and the `contour` key (#0440); both are refused at load.
VALID_RHYTHMIC_ARCH:   frozenset[str] = frozenset({"running","dotted","suspensive","mixed"})  # brief_resolver_affect.py
```

---

## Function: `resolve`

```python
def resolve(
    genres_dir:  Path,
    affects_dir: Path,
    brief:       dict,
) -> ResolvedBrief:
```

Executes the dependency chain (subject_architecture.md §9 (superseded as an implementation reference; see its banner)) and returns a
`ResolvedBrief`. The `brief` dict is a sparse overlay: any field present
in `brief` overrides the genre file value for that field. Fields absent
from `brief` take their genre file defaults.

**Step 1 — Load genre file and overlay brief.**

Locate `genres_dir / f"{brief['genre']}.yaml"`. Raises `FileNotFoundError`
if absent. Load as dict. Overlay field by field with `brief` values.
If `brief` does not contain `"genre"`, raise `ValueError("brief must contain genre")`.
Validate all genre-level fields against their type and constraint (see
domain.md `ResolvedBrief` and the genre schema in subject_architecture.md §7 (superseded as an implementation reference; see its banner)).
Raise `ValueError` naming the offending field on the first failure.

The key sets are closed. A top-level genre or brief key no reader reads is refused at load
(#0380, `brief_keys.py`). One level down (#0397), `_resolve_duetto_schedule` refuses a
`duetto:` key outside `_DUETTO_KEYS` (`deploy_exchange`, `deploy_mirror_stretto`,
`pseudo_third_voice`, `implied_polyphony`). `surface.surface_recipe.surface_recipe_from_block`
refuses a `surface:` key outside the five `SurfaceRecipe` families. Each refusal is an
`AssertionError` naming `<genre>.yaml or its brief`, the block, the key and the legal set.

`subject_length_bars` is DRAWN when the genre names a `subject_length_source` and the brief states no
length: the seed (salted `SEED_SUBJECT_LENGTH_SALT`) picks from `data/mined/<slice>/subject_length.yaml`'s
`bars` counts (`brief_resolver_subject_length`, #0468). That file is written by
`tools/research/mine_subject_length.py` since 2026-09-18 (it had no tool before, only an untracked output
script), and it now also carries a `theme_entry_*` series — the corpus's own head-to-answer
distance. **The loader reads `bars:` and nothing else**, and `bars:` still counts only the onset
measurements, so the draw is unchanged.

**Slice-valued keys.** Several genre keys name a corpus SLICE, one folder under `data/`, that a
reader later uses as a PATH COMPONENT. Each is read through `brief_slice.slice_name(merged=, key=)`,
the one home of the rule. It refuses `/`, `\`, `.` and `..` explicitly, with an `AssertionError`
naming the key. It returns `""` when the genre names none; the reader that needs the slice refuses an
empty one (L021: no default slice).

| key | `ResolvedBrief` field | read by | refused empty when |
|---|---|---|---|
| `subject_length_source` | (drives the draw above) | `brief_resolver_subject_length` | — (no source: the genre's own length) |
| `device_grammar` | `device_grammar` | the imitative Form's development walk (`planner.development_grammar`; fingerprints W1) | an imitative genre plans its development |
| `cadence_vocabulary` | `cadence_vocabulary` | the W3 seam-grade draw (`planner.seam_grade_draw`: `data/mined/<slice>/interior_cadence.yaml`) | a genre sets `confirm_key_seams` |

The W1 session never registered `device_grammar` here. Both keys are in `brief_keys._READ_BY_RESOLVER`,
and `grammar.md`'s genre block and `data/genres/_readme.md` document them. A `cadence_vocabulary`
whose table fails W3's evidence bound (no single work may hold more than half of the cleaned rows)
resolves fine. It is refused at the draw, which names the proxy to declare.

After overlay, the following fields are available:
`metre`, `voice_count`, `subject_length_bars`, `inversion_distances`,
`stretto`, `opening_degree`, `harmonic_rhythm`, `scope`,
`development_journey_major`, `development_journey_minor`, `archetype_bias`,
`opening_octave`, `subject_modulates`, `answer_interval`,
`exordium`, `default_affect`.

The former scalar `instrument_profile` parse was retired (2026-07-10): a genre no
longer authors an instrument profile. The per-voice physical facts (leap, breath)
come from the instrument YAML via `Scoring`/`VoiceCapability`; the resolver only
threads the consort binding (`resolve_instrument`; the retired `instrumentation:` key is refused
even null in `brief_resolver_genre._RETIRED_KNOBS` since K12), and the consort binding's
single-line stems (`InstrumentResolution.line_stems`, `FormationBinding.single_line_stems`;
None with no consort or every part on a keyboard's hand), which the canon's voice bodies read
(since the parts core's K12, nvoice_parts.md S10.6 item 158).

**Step 2 — Resolve affect.**

If `brief` contains `"affect"`, use that value. Otherwise use
`default_affect` from the genre file. Locate
`affects_dir / f"{affect_name.lower()}.yaml"` through
`brief_resolver_affect.load_affect_data`, the one read every affect reader shares
(`driver_scoring.resolve_tension_curve` too). Raises `FileNotFoundError` if absent.
The file must be a mapping, and its key set is closed (#0397): a key outside `AFFECT_KEYS`
is refused with an `AssertionError` naming the file, the key and the legal set. Extract
`mode`, `rhythmic_archetype`, `tempo_term` (optional) and `key_set`.

It closed the set at TWO levels until 2026-09-21, when the nested `interval_vocabulary:`
block and the `contour` / `notes_per_bar` / `sequenceability_weight` keys were retired
entire (operator ruling, #0440): each was parsed, range-validated and carried onto the
`ResolvedBrief`, and read by no planner, realizer or checker.

Validate:
- `mode` in `{"major", "minor"}`.
- `tempo_term` null or a word of `data/rhetoric/tempo_terms.yaml` (`planner.tempo_terms`).
- `rhythmic_archetype` in `VALID_RHYTHMIC_ARCH`.

**Step 3 — Choose home key and build subject_key_path.**

If `brief` contains `"home_key"`, use it. Otherwise choose randomly from
the affect's `key_set` using `random.Random(seed).choice(key_set)`.
`seed` comes from `brief.get("seed", DEFAULT_SEED)`.

(`brief_resolver_journey.resolve_journey`. A Form may require a home mode,
`model.required_home_mode`, and a genre may fix its home key,
`fixed_home_key`.)

The Form supplies the journey's Roman-numeral labels: if `brief` contains
`"key_journey"`, that list is used directly; otherwise
`model.journey_labels(merged, mode_key, tonic, dominant_label, answer_interval, seed, scope)`
returns them (`brief_resolver_journey._build_key_paths`). Each Form travels
its own journey: the imitative Form states the exposition (tonic, then the
dominant for a fifth answer or the tonic again) and draws the development
route from the corpus-mined key-area alphabet (`imitative.imitative_journey`),
at the corpus-typical route length, under the home-mode guard; the
canon engine reads the genre's `development_journey_<mode>` list; other
Forms state their own. Call
`key_journey_resolver.resolve_journey(home_key, journey_labels)`
-> `subject_key_path`. (`key_journey_resolver.truncate_journey` and the
genre's `key_journey_major` / `key_journey_minor` lists of the original
design are no longer on this path.)

The exordium recipe name is resolved in the same step
(`_resolve_exordium`: the genre's `exordium:`, default
`standard_exposition`; the model's `prepare_exordium` validates it).

If `subject_modulates` is True, build `answer_key_path` by calling
`resolve_journey` with the reversed journey (inverted journey: reverse
the list of Roman numeral labels). If `subject_modulates` is False,
set `answer_key_path = None`.

**Step 3b — Draw the composing metre** (`brief_resolver_metre`, operator 2026-08-19).

`metre_palette` builds the metres the piece may be drawn in, in pool order:

1. The genre's figure-pool metres (`device_schedule_metre_palette.mined_metres(schedule_type)`)
   intersected with the metres the corpus profiled a two-voice peer rhythm for
   (`peer_rhythm_source.profiled_metres`), less the genre's `metre_exclude` rulings. A genre with
   no figure pool offers its declared `metre` alone.
2. **The close.** When the Form closes on a retrieved Bach final --
   `model.final_running_subdivision(rhythmic_archetype, continuous_flow, base_subdivision)` is not
   None -- only the metres whose final can be drawn remain:
   `cadence.final_coverage.final_drawable(mode, metre, subdivision, voice_count, authentic_frame)`,
   which reads the draw's own walk. The mode is the home key's (`key_planner.is_major`), the voice count
   the genre's, and `authentic_frame` the Form's (`model.final_frame_authentic()`: whether a two-voice
   close must be a V-I in its own two lines, true for the imitative Form alone).
   These are exactly the inputs `CompositionModel.final_cadence_request` later gives the draw.

An empty palette throws, naming what emptied it -- a declared metre with no final is refused here,
never left for the final to throw mid-plan. The seed then picks one off
`random.Random(seed + SEED_FORM_METRE_SALT)`. Guaranteed over the shipped roster by
`tests/close_coverage_guarantee_test.py` (every genre, every affect, both modes).

**Step 4 — Choose archetype.**

If `brief` contains `"archetype"`, validate it is in `VALID_ARCHETYPES`
and use it. Otherwise choose randomly from `archetype_bias` using
`random.Random(seed + 1).choice(archetype_bias)`.

(The `archetype_pinned` flag that recorded which of the two happened was deleted
2026-09-15: its only reader, the kopfmotiv archetype steer of #0101, was retired with
the kopfmotiv engine at `128812bf`.)

**Step 5 — Determine answer type from opening_degree.**

This is not stored in `ResolvedBrief`; it is determined during generation
by the degree sequence. `opening_degree` is stored and passed to the
generator, which uses it to locate the mutation zone (subject_architecture.md §10 (superseded as an implementation reference; see its banner)).

**Step 6 — subject_modulates consequences.**

Already handled in step 3 (`answer_key_path`). Logged here for clarity:
when `subject_modulates` is True, the generator's Kadenz closing degree
constraint and the CS harmonic skeleton derivation change. These are
enforced in `subject_generator`, not here.

**Step 7 — Stretto offset is not resolved here.**

Not stored in `ResolvedBrief`. The stretto offset is per Kopfmotiv
candidate: `stretto_offset = sum(km.durations)`, computed by the
subject generator when the candidate is scored. Downstream consumers
derive it from the zone boundary
(`sum(pair.subject_durations[:pair.zones.kopfmotiv_end])`;
subject_architecture.md §15 (superseded as an implementation reference; see its banner)).

**Step 8 — Derive strong beat positions from metre.**

Not stored in `ResolvedBrief`; derived at generation time by
`subject_generator` from `metre`.

**Step 9 — Build and return ResolvedBrief.**

All fields now fixed. Construct and return `ResolvedBrief` with all
fields populated. No field may be None except `answer_key_path`
(when `subject_modulates` is False).

**L021 warning.** If any brief field, when combined with genre defaults,
makes generation impossible, log an L021 warning before returning. The
model emits them (`model.emit_warnings(merged, stretto, archetype)`: the
imitative Form's stretto/inversion advisories; other Forms have none).
Impossible combinations caught here (not at generation time):
- (RETIRED 2026-09-28, with the merge of `stretto: expected` into `required`: the
  `stretto == "required"` x `archetype == "sequence"` warning. Its 5-semitone fugue
  Kopfmotiv span limit belonged to the subject generator deleted at 128812bf; no live
  code applies it.)
- `inversion_distances` has two entries and `stretto == "required"`:
  triple-inversion constraint simultaneously with required stretto
  is very restrictive. Not forbidden, but warn:
  `"inversion_distances=[9,11] with stretto=required: combined consonance check is highly restrictive; expect frequent relaxation"`.

---

## Tests

The cases below are the resolver's specified behaviour (`pytest.ini` collects `check_*`). The
suite exercises `resolve` through `tests/brief_resolver_texture_test.py`,
`tests/brief_resolver_episode_test.py`, `tests/brief_resolver_instrument_test.py`,
`tests/brief_round_trip_test.py`, `tests/brief_voice_counts_test.py`,
`tests/genre_block_keys_test.py` and `tests/close_coverage_guarantee_test.py`.

### `test_resolve_minimal_major`
`resolve(genres_dir, affects_dir, {"genre": "invention"})` returns a
`ResolvedBrief` with `genre == "invention"` and `mode == "major"`.

### `test_resolve_minimal_minor`
`resolve(genres_dir, affects_dir, {"genre": "fugue", "affect": "Klage"})` returns
a `ResolvedBrief` with `mode == "minor"`.

### `test_resolve_brief_overrides_genre`
With brief `{"genre": "invention", "harmonic_rhythm": "beat"}`,
assert `resolved.harmonic_rhythm == "beat"`.

### `test_resolve_affect_override`
With brief `{"genre": "invention", "affect": "Klage"}`, assert
`resolved.mode == "minor"`.

### `test_resolve_home_key_in_brief`
With brief `{"genre": "invention", "home_key": "G"}`, assert
`resolved.home_key == "G"`.

### `test_resolve_seed_determinism`
Two calls with identical brief (no home_key) and same seed produce
the same `ResolvedBrief`.

### `test_resolve_seed_variation`
Two calls with briefs differing only in `seed` may produce different
`home_key` (probabilistic; test that the mechanism works by using seeds
that select different indices of a multi-element key_set).

### `test_resolve_subject_modulates_builds_answer_path`
With brief `{"genre": "invention", "subject_modulates": true}`, assert
`resolved.answer_key_path` is not None and has the same length as
`resolved.subject_key_path`.

### `test_resolve_no_modulation_answer_path_none`
Default invention brief: assert `resolved.answer_key_path is None`.

### `test_resolve_unknown_genre`
`resolve(genres_dir, affects_dir, {"genre": "nonexistent"})` raises
`FileNotFoundError`.

### `test_resolve_unknown_affect`
`resolve(genres_dir, affects_dir, {"genre": "invention", "affect": "Unknown"})` raises
`FileNotFoundError`.

### `test_resolve_missing_genre_key`
`resolve(genres_dir, affects_dir, {})` raises
`ValueError("brief must contain genre")`.

### `test_resolve_bad_harmonic_rhythm`
Brief with `"harmonic_rhythm": "triplet"` raises `ValueError`.

### `test_resolve_explicit_key_journey`
Brief with `"key_journey": ["I", "V"]` produces
`len(resolved.subject_key_path) == 2`: an explicit route overrides the Form's own journey.

(Two cases of the original list are retired: `test_resolve_scope_truncates_journey`, since
`scope` no longer truncates the Form's journey (the imitative route length is the corpus-typical
one), and `test_resolve_l021_warning_stretto_sequence`, whose warning was retired 2026-09-28,
above.)
