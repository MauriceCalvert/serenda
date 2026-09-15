---
id: 380
slug: genre-brief-and-instrument-files-accept-unknown-keys
severity: medium
disposition: implemented
scope: brief, playability
rules: [L021, A003]
blocked_by: []
---

## Problem

Genre, brief and instrument files accept keys that no code reads, so a typo or a retired knob rides
through silently -- the failure L021 ("throw at source with a message naming what failed") exists to
make impossible.

- **Genre YAML and briefs.** `brief_resolver_genre._RETIRED_KNOBS` (`src/brief/brief_resolver_genre.py:35`)
  refuses three retired knobs by name (`figure_trading`, `harmonic_shape`, `da_capo`). Any other
  unread key is accepted. Legal keys are read in three places -- the genre YAML, the merged
  genre+brief dict, and the driver's brief dict -- and `tension_curve` is a live driver key, so no one
  reader holds the whole legal set.
- **Instrument YAML.** `validate_instrument_data` (`src/playability/playability_schema_loader.py:38`)
  checks `name`, `actuators`, `range`, `max_simultaneous`, the breath keys, `reach` and
  `harmonics_fundamental`, and refuses no undeclared key. `gm_program` and `tessitura_low` /
  `tessitura_high` are read by `driver_scoring` (`:79`, `:91-92`, `:137`, `:146-147`) but never
  validated at load: `Instrument.__post_init__` asserts the tessitura bounds only when a piece
  composes, and `gm_program` is `int()`-cast with no 0-127 check.

## Repro

```
git grep -n "_RETIRED_KNOBS" -- src/brief
git grep -n "gm_program\|tessitura_" -- src/driver_scoring.py src/playability/playability_schema_loader.py
```

Add a misspelt knob (`figure_tradng: true`) to a copy of a genre YAML and compose it: it composes.
Add `gm_progam: 40` to a copy of an instrument YAML and pass it to `validate_instrument_data`: it is
accepted.

## Ruling (operator, 2026-09-15)

Refuse unknown keys (survey tranche B, question 2), with one allowlist per file kind, owned by the
code that reads it:

- **Genre YAML and briefs:** the union of the keys the brief resolvers, `resolve_knobs` and the
  driver's brief dict read, `tension_curve` included. The refusal names the file, the key and the
  legal set, and keeps `_RETIRED_KNOBS`' "why it was retired" message for the retired names.
- **Instrument YAML:** `validate_instrument_data` refuses an undeclared key and gains `gm_program`
  (int, 0-127) and `tessitura_low` / `tessitura_high` checks at load.

Every allowlist ships a must-reject fixture (E007).

## Why its own session

Enumerating the legal set means reading every reader across `brief/`, `composition_model/` and the
driver, and shipped YAMLs will surface keys that are present but unread; each needs a decision
(retire the key, or wire it). That is wider than the survey close-out that asked the question.

## Resolution (2026-09-15, commit pending operator approval)

The ruling is implemented. No notes change: the change adds validation only, and every shipped genre,
brief and instrument file passes it. Nothing generative changed, so no compose was run.

**Genre YAML and briefs.** The allowlist is `src/brief/brief_keys.py`, one set per reader, enumerated
by reading each reader:

- `brief_resolver_genre` and `vector_resolver`.
- `brief_resolver.resolve` and its helpers.
- The split resolvers: journey, instrument, tempo, metre and canon.
- The Forms: `ImitativeModel.resolve_knobs` / `emit_warnings` (inherited by `CanonModel` and
  `CanonEngineModel`), `PeriodicModel.resolve_knobs`, and `CanonEngineModel.journey_labels`.
- The brief-dict readers: `vector_resolver`, `brief_resolver_journey`, `brief_resolver`, and
  `driver_scoring.resolve_tension_curve` for `tension_curve`.

The allowlist has two views. A genre FILE may carry only keys read off the merged dict
(`GENRE_FILE_KEYS`). A BRIEF may also carry the per-run keys read off the brief alone
(`BRIEF_ONLY_KEYS`: genre, seed, home_key, key_journey, archetype, affect, borrow_mine, subject_stem,
tension_curve).

`_load_and_overlay` refuses, in this order:

1. `borrow_mine` in a genre file.
2. A retired knob, with the `_RETIRED_KNOBS` message kept.
3. `composition_model:`. This assert moved from `_validate_core` with its message verbatim, so it
   still names the rename.
4. Any other key no reader reads, naming the file, the key(s) and the legal set.

A genre file that is not a mapping is refused too.

- The #0375 inert knobs `codetta` and `bass_idiom` stay legal, with a comment citing #0375.
  `archetype_bias_refinement` is an AFFECT-file key, so it is outside this allowlist.
- The one present-but-unread key in shipped data is `name` (all 17 genre files). It stays legal as
  `UNREAD_KEYS`, with a #0380 comment; see the open question below.

**Instrument YAML.** `validate_instrument_data` now:

- refuses an undeclared key at the top level, in each actuator, and in each `reach` block (per
  method);
- checks `gm_program` is an int (not a bool) in `[0, MIDI_DATA_MAX]`;
- checks `tessitura_low` / `tessitura_high` are ints inside the range, via
  `common.domain_instrument.assert_tessitura_in_compass`, the rule `Instrument.__post_init__` now
  shares.

The allowlists and field checks live in the new `playability_schema_fields.py`; the breath checks
moved there too, for M008. `load_instrument_data` is now the one validated read, used by:

- `load_instrument_reach`;
- `driver_scoring` (`keyboard_scoring`, `_monophonic_instrument`, `_instrument_actuator_count`);
- `brief_resolver_instrument._instrument_is_keyboard`;
- `exordium_octave._load_tessitura_ceiling`.

A compose therefore validates what it reads. Before this, `driver_scoring` read `gm_program` and
tessitura raw. No shipped instrument carries an unread key.

**Tests** (E007 rejects):

- `tests/brief_keys_test.py`:
  - Controls: every shipped genre file and brief loads.
  - Rejects: a misspelt knob in a genre file (the message names the file, the key and the legal
    set); a misspelt knob in a brief; `seed` in a genre file; a non-mapping genre file.
  - `composition_model:` keeps its rename message.
  - The allowlist is checked against the readers' source both ways, and the source scan has its own
    reject fixture.
- `tests/instrumentation_playability_test.py`:
  - Rejects: an undeclared top, actuator or reach key; `gm_program` 128, -1, true, "40" or 40.0;
    seven bad tessitura bounds; a bad file read through `load_instrument_data`.
  - Accepts `gm_program` 0 and 127, and `Instrument` keeps the shared rule.
  - The existing shipped-library control now runs the new checks.

Targeted run: 149 passed, across these test files: brief_keys, brief_retired_knob,
instrumentation_playability, vector_resolver_idiom, driver, tempo_term, keyboard_consort_scoring,
voice_capability, tessitura, playability_compass, mined_refusal_gate, composition_model,
compose_consort_flag and compose_affect_flag.

**Docs:**

- `data/genres/_readme.md`
- `data/instruments/_readme.md`
- `src/brief/_readme.md`
- `src/playability/_readme.md`
- `docs/Tier2_Architecture/playability.md` (sections 7, 9 and 10)
- `docs/Tier1_Normative/grammar.md` (the genre and instrument productions)

**Open for the operator:**

1. `name:` is read by nothing. The header, trace and file names use the preset stem. Retire it from
   the 17 genre files (recommended), or wire it into the header?
2. The allowlist is per file kind, as ruled, not per Form. So a key one Form reads stays legal where
   the active Form ignores it, for example `development_journey_*` in `prelude.yaml` and
   `prelude_arch.yaml`, or `subject_length_bars` in `prelude.yaml`. Recommended: leave it per file
   kind.

**Integration onto master, and the `name:` ruling (operator, 2026-09-15).** This supersedes the
`bass_idiom` and `name` bullets above and answers open question 1.

- **`name:` is retired.** It is removed from all 17 genre files and from the test fixtures that carried
  it. `brief_keys.UNREAD_KEYS` is deleted, and `name` joins `brief_resolver_genre._RETIRED_KNOBS`
  with the reason "read by nothing: the preset file's stem is the genre's identity, and no header ever
  printed it". A genre file or brief still setting it is refused by name
  (`brief_retired_knob_test` rejects it from a genre file). Every legal key now has a reader, save the
  two `development_journey_*` keys read by concatenation.
- **`bass_idiom` leaves the allowlist.** Master retired it in survey tranche D (`ff98a95f`), so
  `_RETIRED_KNOBS` is now the only thing that names it.
- **`invertible` joins the allowlist.** Master added the genre `invertible:` flag (`eafbbbed`, read by
  `brief_resolver._resolve_invertible`, set in duetto, invention and sinfonia). It is in
  `_READ_BY_RESOLVER`, added while rebasing onto master.
