# taxonomy

**The genre-taxonomy matrices.** Two files: `legality.yaml` is the Occasion x Form x Idiom
legality matrix the brief layer resolves a genre triple against; `suites.yaml` is the
movement sequence for each assembly occasion (suite / partita). Both are DATA, never an `if`
chain — adding an occasion, idiom or suite ordering stays a YAML edit (A003;
genre_taxonomy.md S3). Terms (genre_taxonomy.md S2): **Form** = the composition-model spine-grammar (the
registered set); **Idiom** = the surface manner (closed vocabulary `VALID_IDIOMS`).

## legality.yaml

Loaded and defensively validated by **`brief/legality_matrix.py`** (`load_legality` ->
`Legality`); queried by **`brief/vector_resolver.py`** to (a) infer an omitted Form from the
occasion's default, (b) reject an occasion x Form pair outside the matrix, and (c) seed-draw
or validate the Idiom against the Form's legal set. Two top-level mappings, both required
non-empty.

### `forms:` — Form -> the idioms it legally admits

- Each key is a Form name; its one field is **`legal_idioms`**, a list of idiom names. Every
  name must be in `VALID_IDIOMS` or `_validate_matrix` throws. An **empty list is a valid
  answer**, not a missing entry: `device_schedule` and `prelude_arch` own their surface below
  the axis and admit no idiom choice (#0306); `assembly` is a container and carries none.
  Current Forms: `imitative`, `canon`, `canon_engine`, `periodic`, `device_schedule`,
  `prelude_arch`, `assembly`. `VALID_IDIOMS` holds exactly the five idioms these rosters name:
  the seven no Form admitted were retired 2026-09-15 (#0375), and one requested anyway is refused
  with its reason (`vector_resolver._RETIRED_IDIOMS`).

### `occasions:` — occasion -> group, Forms, defaults

Each key is an occasion; its value is a mapping. `legality_matrix.Legality` exposes exactly
these fields:

- `group` — the occasion group; must be in `VALID_OCCASION_GROUPS` (`free`, `imitative`,
  `dance`, `ground`, `song`, `assembly`; `ground` and `song` hold no occasion today). Validated.
- `default_form` — the Form chosen when the brief names none. **Must appear in this
  occasion's `legal_forms`** or validation throws.
- `legal_forms` — non-empty list of the Forms the occasion may take. Required.
- `default_idiom` — optional. When present it pins the occasion's characteristic surface and
  must be in `VALID_IDIOMS`; absent, the resolver seed-draws from the Form's legal set (and
  `Legality.default_idiom` returns `None`).
- `preset` — optional. Names the `data/genres/<preset>.yaml` that supplies performance
  defaults; **defaults to the occasion name** (`Legality.preset` uses `.get(..., occasion)`).
- `charter_blocked` — optional bool (only `sinfonia` sets it). NOT read by the resolver;
  consumed by the sample-generation tooling (`tools/genresamples*.py`) to skip an occasion
  the genre-pluralism charter blocks from batch sampling.

Any other key on an occasion (none today) is parsed but unread. An occasion may sit in the
matrix before its Form is reachable in code; placement and reachability are separate facts
(vm_migration.md S5.6). An occasion with no preset is not kept, though: the fifteen the M010 roster
cull left without one were retired 2026-09-15 (operator ruling, #0375), and the file's header
records their rows and how to restore one (its preset first).

## suites.yaml

The movement sequence for each **assembly** occasion. Loaded by
**`assembly/suite_composer.py`** (`_SUITES_PATH`), which reads the list for the occasion and
composes each movement genre in turn in a shared home key. It sits ABOVE the Form axis — no
composition_model of its own.

**PARKED (operator ruling 2026-09-15, #0375).** Every shipped suite names dance presets culled at
`ca21c0b0`, so `compose_suite` refuses each one before composing any movement, naming the missing
presets (`_assert_movements_composable`). A suite comes back by rebuilding its movement list on live
presets.

- Top-level **`suites:`** maps an occasion name to its value. A value is **either**:
  - a bare **list of genre-preset names** (`suite: [allemande, courante, sarabande,
    minuet]`) — each names a `data/genres/<movement>.yaml`; or
  - a **mapping** `{consort, movements, home_key?}` — `consort` binds one `data/consorts/<name>` across
    the whole set, `home_key` (optional) is the key Composer composes the work in when its brief
    names none (`sonata_da_chiesa: D`; a genre file may not carry `home_key`), and `movements` is a list of per-movement mappings `{genre, ...overrides}`
    where any extra key (`tempo`, `harmonic_rhythm`, `seed`, ...) is a per-movement brief
    override applied without editing the shared preset. `florence` is the current mapping
    example (alto recorder + bass viol, per-movement tempi, `seed: 5` pinned on the gigue so
    it does not collide with the same-metre sicilienne).

Current entries: `suite`, `partita`, `florence`. Each occasion listed here must be an
`assembly`-group occasion in `legality.yaml`.
