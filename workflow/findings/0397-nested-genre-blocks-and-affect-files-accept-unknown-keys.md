---
id: 397
slug: nested-genre-blocks-and-affect-files-accept-unknown-keys
severity: medium
disposition: open
scope: brief, surface
rules: [L021, A003]
blocked_by: [375]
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
