---
id: 0082
slug: lab-manifest-aborts-for-genres-lacking-subject-length
severity: high
disposition: implemented
scope: tools/lab
rules: [A003, D003, D010]
blocked_by: []
---

# Lab manifest aborts for genres that carry no subject — page shows only titles

## Repro

1. In the lab, select a figuration/variation genre (prelude, minuet, or
   chaconne) with any affect, or restore a session that last used one.
2. The page renders the toolbar and the filter chips but **no knob
   panels** — "the lab is broken, only displays titles". Persists across
   reload (the genre is in `localStorage.serenda_lab.brief`).

## Cause

`tools/lab/manifest.yaml` declares a **curated** knob `subject_length_bars`
in the `genre` group, sourced from `data/genres/{genre}.genre.yaml`.
That key exists only for imitative genres (invention, fugue_2, full,
sinfonia). Figuration (prelude) and variation (chaconne, minuet) genres
omit it **by design** — `data/genres/prelude.genre.yaml` documents that a
figuration genre carries none of the subject/answer knobs.

`build_manifest` resolved the curated key with `get_at`, which asserts on
a missing key. The assertion aborted the **entire** manifest, the
`/api/manifest` call returned `{"error": ...}`, and the frontend
`loadManifest` swallowed it silently (empty error banner) — so
`state.manifest` stayed null and `renderGroups` returned early, leaving
the panel area blank. Two faults: a curated knob assumed genre-uniform
when it is genre-specific (A003 — the rule data overreached its scope),
and a load failure presented as a blank page instead of a visible error
(D003).

The failing genres were never exercised by any test — every
`build_manifest` check used invention/fugue_2.

## Resolution

- `lab_core.has_at` — non-asserting path probe, sibling of `get_at`.
- A curated manifest entry may set `optional: true`; `build_manifest`
  omits it when the key is absent (`has_at` False) instead of aborting.
  A required (non-optional) knob with a missing key still throws — typo
  safety preserved.
- `manifest.yaml`: `subject_length_bars` marked `optional: true`.
- Frontend `loadManifest` now surfaces a manifest failure as a red banner
  (`manifest failed for <genre>/<affect>: …`) rather than a blank page.
- Tests: every genre builds a manifest; the optional knob appears for
  invention and is omitted for prelude; `has_at` truth table; a required
  missing key still asserts (falsifiable).
