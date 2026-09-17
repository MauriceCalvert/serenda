# affects

**One named affect per file.** An *affect* is the baroque passion a genre is composed in
(`Freude` = joy, `Klage` = grief, ...); `<affect>.yaml` sets mode brightness, tempo
character, interval vocabulary, contour and the default dramaturgic arc. A genre's
`default_affect` (or a `--affect` brief flag) names the stem; the loader lower-cases it and
opens `<name>.yaml`. Eight files ship: `freude`, `klage`, `majestaet`, `sehnsucht`,
`seufzer`, `stolz`, `zaertlichkeit`, `zorn`.

Every file is one instance of the same schema, documented once below. The load, parse and
validation live in **`brief/brief_resolver_affect.py`** (`resolve_affect`); the resolved
values thread into the `ResolvedBrief`. Two keys are read by other modules (noted per key);
one more, `name`, is read by no production reader (below).

The affect YAML is treated as untrusted external data: an out-of-set value is a hard error
naming the fix, never a silent fallback.

**The key set is closed at both levels (#0397).** `load_affect_data` is the one read every
affect reader goes through (`resolve_affect`, and `driver_scoring.resolve_tension_curve`). It
refuses a file that is not a mapping, a file without an `interval_vocabulary:` mapping, and any
key no reader reads, at the top level or inside `interval_vocabulary:`. The message names the
file, the block, the key and the legal set, so a misspelt `contuor:` no longer rides through as
the default `mixed`. The legal sets are `AFFECT_KEYS` (one group per reader) and
`INTERVAL_VOCABULARY_KEYS` (the `IntervalVocabulary` fields). Add a key only together with its
reader, and add it to that reader's group or the load refuses it.

## The keys

### Consumed by `brief_resolver_affect.py` (required unless noted)

- `mode` — `major` or `minor` (`VALID_MODES`). Sets the scale the piece is built on.
- `rhythmic_archetype` — one of `running`, `dotted`, `suspensive`, `mixed`
  (`VALID_RHYTHMIC_ARCH`). `running` makes the piece draw its final from Bach's real finals
  (`composition_model/base.py`).
- `notes_per_bar` — `[min, max]`, two positive ints with `max >= min`. The subject/figure
  density band. Validated as exactly a two-element list of positive ascending ints.
- `contour` — `arch`, `ascending`, `descending`, or `mixed` (`VALID_CONTOURS`). **Optional;
  default `mixed`** (via `.get`). Note `zaertlichkeit`/`zorn` carry `mixed` because the once
  used `wave` is not a valid contour — an undulating wave reads as mixed.
- `tempo_term` — an Italian tempo term (`Allegro`, `Grave`, `Maestoso`, ...). **Optional;
  may be null**, which means "leave the score unmarked". When present it must be in
  `data/rhetoric/tempo_terms.yaml`'s words (`planner.tempo_terms`) or the parse throws. The BPM is derived from
  this term in the piece's metre/density context downstream (finding #0065); a genre's own
  `tempo:` overrides.
- `sequenceability_weight` — float in `[0.0, 1.0]`. How readily the subject may be
  sequenced.
- `key_set` — a non-empty list of key names in this affect's mode (major `[C, G, D, ...]`,
  minor `[Cm, Dm, ...]`). Also read by `brief/brief_resolver_journey.py`, which seed-draws
  the piece's home key from it.
- `interval_vocabulary` — a mapping parsed into `common.domain.IntervalVocabulary`. All five
  sub-keys are read:
  - `step_bias` — float `[0.0, 1.0]`; how strongly the line prefers steps over leaps.
  - `max_leap_semitones` — int; the largest leap admitted.
  - `ascending_bias` — float `[0.0, 1.0]`; upward vs downward tendency.
  - `chromaticism` — `none`, `chromatic_passing`, or `augmented_sixth`
    (`VALID_CHROMATICISM`).
  - `min_characteristic_leap_semitones` — int; the smallest leap that counts as
    characteristic. **Required** — the parser asserts its presence explicitly.

### Consumed elsewhere

- `default_tension_curve` — a curve name in `data/rhetoric/tension_curves.yaml`. **Required**
  (v1_plan ruling 4): `driver_scoring.resolve_tension_curve` asserts it exists and uses it as
  the arc when the brief names no `tension_curve`. It reads the file through
  `load_affect_data`, so it refuses an undeclared key too. Not read by `_parse_affect`.

### Read by no production reader

- `name` — the affect's display name. The loader keys off the filename stem, not this, and
  nothing under `src/` reads it. The lab's toolbar (`tools/lab/lab_core.meta`) keys its affect
  menu off it, so it is not provably unread and stays legal.

### Removed

- `key_character`, a `bright` / `dark` gloss on the key set, was read by nothing at all (not
  `src/`, not the tools, not the lab). It was removed from all eight files 2026-09-16 when the
  key set closed (#0397), and a file still carrying it is refused.
- `archetype_bias_refinement`, a list of subject archetypes the affect leaned toward, had no
  reader either and was removed from every affect file 2026-09-15 (operator ruling, #0375). A
  stale copy is now refused too.
