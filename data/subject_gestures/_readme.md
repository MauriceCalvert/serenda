# subject_gestures

**The head-gesture (kopfmotiv) vocabulary.** One file, `head_gestures.yaml`: a table of
curated subject openings that couple a melodic SHAPE to a RHYTHM. It is the Phase-S gesture
pool the subject generator biases toward when seeding a fugue/invention subject's opening.

Loaded and validated by **`theory/gestures_vocab_load.py`** (`load_head_gestures`, re-exported
through `theory/gestures.py`); consumed by the subject generator
(`subject_generator/kopfmotiv_archetype.py`, `generate.py`) and the seed builder
(`theory/gestures_seed_build.py`). The path is `data/subject_gestures/head_gestures.yaml`,
overridable via the `SERENDA_HEAD_GESTURES` env var. The load is cached per process. The
loader header calls the table "dormant" — a subject only draws from it when
`gesture_pool_bias` is non-zero; otherwise the plain enumeration seeds the opening.

## Schema — one entry per gesture

The file is a mapping of gesture-name -> gesture. A gesture defines shape, not pitches: an
interval type is a signed diatonic move (`direction` = +1 ascending / -1 descending), so the
same entry realises in either direction unless pinned. Each entry:

- `interval_types` — **required** non-empty list drawn from the closed set `step` (+/-1),
  `skip` (+2), `leap` (3..max KM interval), `back` (gap-fill contrary to direction), `hold`
  (0, repeated note). An unknown type throws.
- `rhythm` — **required** non-empty list of duration strings. Its length must be
  `len(interval_types) + 1` (N intervals span N+1 notes) or the load throws. Each duration is
  parsed as a `Fraction` and must be a valid note value — `VALID_DURATIONS` plus the dotted
  half `3/4` (the single L006 exception the compound openings use).
- `archetype` — the subject archetype the gesture belongs to (`scalar`, `triadic`,
  `chromatic`, `rhythmic`, `compound`, `dance`). Read into the internal dict as a string;
  defaults to `""` if absent. The file groups its entries under these six.
- `metre_filter` — optional. A list of metre strings (`["4/4", "2/2"]`) the gesture is
  admissible in; absent means all metres. Validated as a list of strings.
- `force_direction` — optional. `ascending` or `descending` to pin the realised direction;
  absent means either. Any other value throws.
- `chromatic_inflections` — optional. A list of note indices the generator chromaticises at
  render time (chromatic gestures only). Present in the YAML and read by the generator's
  render step; `gestures_vocab_load` itself does not carry it into the normalised dict.
- `character` — a one-word expressive label (`driving`, `solemn`, `lament`, ...). Free text,
  documentation only; not read by the loader.

Comments in the file header restate the `interval_types` vocabulary and the `metre_filter` /
`force_direction` conventions; they are the authoritative in-file legend but the code above is
the actual contract.
