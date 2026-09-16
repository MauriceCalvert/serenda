---
id: 397
slug: nested-genre-blocks-and-affect-files-accept-unknown-keys
severity: medium
disposition: implemented
scope: brief, surface
rules: [L021, A003]
blocked_by: []
---

## Problem

#0380 closed the key sets of genre, brief and instrument files at the top level. One level down, and
in the affect files, a misspelt or retired key still rides through silently. That is the same
failure L021 forbids.

- **`duetto:`** (`brief_resolver._resolve_duetto_schedule`) reads four keys with `.get` and refuses
  none: `deploy_exchange`, `deploy_mirror_stretto`, `pseudo_third_voice`, `implied_polyphony`. A
  misspelt `deploy_exchang: [10]` silently becomes "no exchange": the duetto loses its exchange
  devices and nothing says why. `data/genres/duetto.yaml` carries this block.
- **`surface:`** (`surface.surface_recipe.surface_recipe_from_block`) checks that the five families
  are present and ignores any extra key. No shipped genre carries a `surface:` block today.
- **Affect files** (`data/rhetoric/affects/*.yaml`, eight files) are read by
  `brief_resolver_affect._parse_affect`: `mode`, `rhythmic_archetype`, `notes_per_bar`, `contour`,
  `tempo_term`, `sequenceability_weight`, `key_set`, and five `interval_vocabulary` keys. No unknown
  key is refused at either level. `contour` is optional with a default, so a misspelt `contuor:`
  silently yields `mixed`. Other modules also reach the affects directory (`driver_scoring`,
  `midi.subject_writer`, `midi.subject_writer_shared`); the session enumerates every reader, as #0380
  did.
- **The contrast.** `canon:` already refuses unknown keys: `canon.canon_spec._overlay_preset` does,
  and `canon_spec_time` refuses unknown `canon.solver` keys.

## Repro

Verified 2026-09-15 on `33f7155e`, with `src` on the path:

- `_resolve_duetto_schedule({"duetto": {"deploy_exchang": [10], "pseudo_third_voice": True}})`
  returns `((), False, True, False)`.
- `surface_recipe_from_block({...the five families..., "voicng": "x"})` returns a `SurfaceRecipe`.
- A copy of `freude.yaml` with `contuor: arch` appended resolves through `resolve_affect`.

## Fix sketch

Follow #0380's pattern, with one allowlist per block, owned by its reader.

- The duetto knob set sits beside `_resolve_duetto_schedule`, and `_FAMILIES` in `surface_recipe`
  becomes the closed set.
- An affect allowlist covers every affect reader, including the nested `interval_vocabulary`.
- `playability_schema_fields.assert_declared_keys` is a reusable shape for these refusals.
- Each refusal names the file, the block, the key and the legal set, and ships a must-reject
  fixture (E007). Shipped data must still load.

## Why its own session

- **Scope.** #0380's ruling covered top-level genre, brief and instrument files only. Confirm with
  the operator that it extends to nested blocks and affect files.
- **Readers.** Every affect reader must be enumerated first.
- **Blocker.** Blocked by #0375: its in-flight retire-all follow-on edits the affect files (the
  inert `archetype_bias_refinement`). The affect allowlist should be drawn after that lands. The
  `duetto:` and `surface:` halves do not depend on it.

## Resolution (2026-09-16, branch `s/f0397-nested-unknown-keys`)

**Operator ruling, 2026-09-16:** extend #0380's unknown-key refusal to the nested genre blocks and the
affect files. The blocker is gone: #0375's retire-all landed (`8ebca3b1`), so `blocked_by` is cleared and
the affect allowlist is drawn from the affect files as they are on master. No notes change.

### The readers, enumerated

- **`duetto:`** has one reader, `brief_resolver._resolve_duetto_schedule`. Everything downstream reads the
  four `ResolvedBrief` fields, never the block.
- **`surface:`** has one reader, `surface.surface_recipe.surface_recipe_from_block`, called by
  `brief_resolver.resolve`. No shipped genre carries the block.
- **Affect files** have two production readers:
  - `brief_resolver_affect`, through `resolve_affect`. Its old `_load_affect` is now `load_affect_data`,
    followed by `_parse_affect`.
  - `driver_scoring.resolve_tension_curve`, which read the YAML raw.
- **The other modules that reach the affects directory read no keys:**
  - `tools/compose_brief_args._assert_affect` lists the file stems.
  - `midi.subject_writer_shared.AFFECTS_DIR`, re-exported by `midi.subject_writer`, is a path constant
    nothing reads through.
  - The lab's `tools/lab/lab_core.meta` reads `name`, `key_set`, `default_tension_curve` and its curated
    numeric knobs. It was not touched: the lab is to be rewritten (operator, 2026-09-03).

### The closed key sets, one per block, beside its reader

- **`duetto:`** is `brief_resolver._DUETTO_KEYS`: `deploy_exchange`, `deploy_mirror_stretto`,
  `pseudo_third_voice`, `implied_polyphony`.
- **`surface:`** is `surface_recipe._FAMILIES`: `register`, `rhythm`, `deployment`, `accompaniment`,
  `voicing`. It is now read off `SurfaceRecipe`'s fields. Before, it was a literal duplicating
  `common.domain_surface._FAMILIES`.
- **The affect top level** is `brief_resolver_affect.AFFECT_KEYS`, one group per reader:
  - the parser: `mode`, `rhythmic_archetype`, `notes_per_bar`, `contour`, `tempo_term`,
    `sequenceability_weight`, `key_set`, `interval_vocabulary`;
  - the tension curve: `default_tension_curve`;
  - the lab: `name`.
- **`interval_vocabulary:`** is `INTERVAL_VOCABULARY_KEYS`, the `IntervalVocabulary` fields:
  `step_bias`, `max_leap_semitones`, `ascending_bias`, `chromaticism`,
  `min_characteristic_leap_semitones`.

### The refusals

Each is an assert, never a catch (L001). Each message names the file, the block, the offending key(s)
and the legal set.

- **`duetto:`** refuses right after the mapping check, before the value checks. The file is named as
  `<genre>.yaml or its brief`, because the merged dict overlays the brief on the genre file.
- **`surface:`** refuses after the mapping check and **before** the missing-family check, so `voicng`
  written in place of `voicing` is reported as the typo, not as a missing family.
- **Affect files.** `load_affect_data` is the one validated read, the #0380 `load_instrument_data`
  pattern. It checks four things in order:
  1. the file is a mapping;
  2. its top-level keys are declared;
  3. it carries an `interval_vocabulary:` mapping;
  4. that block's keys are declared.

  `resolve_affect` and `driver_scoring.resolve_tension_curve` both read through it. The tension-curve
  read therefore refuses exactly as the resolver does, and `driver_scoring` no longer imports `yaml`.

### Dead keys

- **`key_character`** (all eight affect files) was read by nothing: not `src/`, not the tools, not the
  lab. It was removed from the eight files and is now refused. `definitions.md` § Key Characters keeps
  the vocabulary and records the removal.
- **`name`** (affect files) has no production reader, but the lab's toolbar reads it, so it is not
  provably unread. It stays legal (`_READ_BY_LAB`). **Open for the operator:** retire it, as the genre
  `name:` was retired (#0380)?
- **Inert, not dead.** `contour`, `notes_per_bar`, `sequenceability_weight` and `interval_vocabulary` are
  read by the parser, so they stay legal, but nothing downstream consumes them. Filed as **#0440** for a
  retire-or-wire ruling.

### Evidence

- **Prediction, written before editing:** no note changes. The refusals reject only keys no shipped file
  carries once `key_character` is gone, and `resolve_tension_curve` reads the same value through the
  shared read. So every output file of duetto, invention and prelude C/1000 is byte-identical.
- **Test:** HEAD `eb814631` was exported with `git archive` and selected with `PYTHONPATH`
  (`module.__file__` probed), then composed in the same checkout as the branch. The prelude reads
  `zaertlichkeit.yaml`; the other two read `freude.yaml`.
- **Result: every prediction held.** All 25 files are byte-identical: `.note`, `.mid`, `.human.mid`,
  `.brief`, `.trace`, `.ly`, `.mxl`, `.artefacts` for each piece, plus `batch_summary.txt`.
  - duetto: 48 bars, 790 notes, 0 errors.
  - invention: 37 bars, 536 notes, 0 errors, 1 warning.
  - prelude: 22 bars, 198 notes, 0 errors.
- **Checks:**
  - `lawcheck --new-only` is clean on every changed module and test.
  - Measured M008: `brief_resolver_affect` 77 statements (`_validate_affect` 23, `load_affect_data` 13),
    `surface_recipe` 12, `driver_scoring` 62.
  - `brief_resolver.py` (87) predates the M008 cutoff; `resolve` is at 30.

### Tests (E007 rejects)

- **`tests/genre_block_keys_test.py`:**
  - Control: every shipped genre file passes both block readers.
  - Rejects: the repro `deploy_exchang: [10]` at the reader; an undeclared `duetto:` key and an extra
    `voicng` in `surface:`, each through `resolve`, whose message names `<genre>.yaml or its brief`.
- **`tests/affect_keys_test.py`:**
  - Control: every shipped affect file loads through both readers.
  - Rejects: `contuor`; a misspelt nested `step_bais`; a non-mapping file; an `interval_vocabulary` that
    is missing or a list; `contuor` through the tension-curve reader.
  - The allowlist is proven against its readers' source in both directions (only `name` is legal and
    unread), and the scan ships its own reject fixture.
- **`tests/surface_contract_test.py`:** the calls are keyword-only now. New rejects: the five families plus
  `voicng`, and `voicng` replacing `voicing`, which is reported as undeclared, not missing.
- **`tests/tempo_term_test.py`:** its bad-`tempo_term` fixture carried `key_character` and a stray
  `default_affect`, which the closed set would have refused first. Both are removed, so `tempo_term`
  stays the only fault.

**Targeted run:** 100 passed and 1 failed, across these files: affect_keys, genre_block_keys,
surface_contract, tempo_term, driver, brief_keys, brief_retired_knob, compose_affect_flag,
invertible_flag, chord_quality_opt_in and composition_guide_paths.

The one failure is pre-existing: `tempo_term_test::check_midi_carries_derived_bpm_matching_term`. Invention
C/42 refuses in the exposition's octave dodge. The test passes at `68275514` (`d2e9e51d^`) and fails
identically at `d2e9e51d` (#0408) and at the untouched baseline `eb814631`. Filed as **#0441**.

### Docs

- `data/rhetoric/affects/_readme.md`
- `data/genres/_readme.md`
- `src/brief/_readme.md`
- `src/surface/_readme.md`
- `docs/Tier1_Normative/grammar.md`: the affect production; the new `duetto_block` and `surface_block`
  productions; `IntervalVocabulary` gains its missing `min_characteristic_leap_semitones`.
- `docs/Tier1_Normative/definitions.md` (§ Key Characters)
- `docs/Tier4_Specs/brief_resolver.md`: Steps 1-2, including the stale `rhythm_density` validation.
- The `tools/compose_brief_args.py` docstring.
- The guide: `digests.json` and `frag/19_rhetoric.html`, with `docs/Tier5_Guides/composition_guide.html`
  rebuilt.

`docs/Tier2_Architecture/subject_architecture.md` still lists `key_character`. It is left as it is,
because its banner marks it superseded as an implementation reference.
