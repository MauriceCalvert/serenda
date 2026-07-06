---
id: 134
slug: dance-overlay-not-wired
severity: medium
scope: data/genres/{allemande,courante,sarabande,gavotte,bourree,rigaudon}.genre.yaml, src/brief, data/dances
rules: []
blocked_by: []
disposition: open
---

# Dance occasions compose the plain periodic gait — the metric-rhythmic overlay is not wired

genre_taxonomy.md Phase 3 ships the dance members as **occasions** over the
periodic Form (allemande, courante, sarabande, gavotte, bourrée, rigaudon; more
to come — passepied 3/8, loure 6/4, hornpipe 3/2, gigue as imitative). They
compose fault-clean, but as the *generic* periodic gait in the dance's metre and
tempo — **without** the characteristic dance overlay that gives each its identity:
the sarabande's weighted second beat (F0084), the gavotte's half-bar upbeat
(F0083), the bourrée's quarter upbeat, the courante's cadential hemiola, etc.

The overlay is fully specified in
[dance_idiom_model.md](../../docs/Tier3_Design/dance_idiom_model.md) (a
`data/dances/<dance>.dance.yaml` base layer overlaid below the genre file, with a
`dance:` reference and findings F0083–F0086) but the SPEC was merged without a
BUILD (memory: dance-idiom-model-design). Until it lands, a sarabande and a
gavotte differ only in metre/tempo, not in gait character.

## Repro

`python tools/compose.py --genre sarabande --home-key Am --seed 42` and
`--genre gavotte --home-key C --seed 42`: both render a plain periodic gait; the
sarabande has no beat-2 stress, the gavotte no half-bar upbeat.

## Fix

Build the overlay per dance_idiom_model.md (F0086's byte-identity-when-no-dance
guard first, per the dance build order), then reference `dance: <name>` from each
dance occasion's preset. The Phase-3 presets are the thin instantiations the spec
anticipates (§2), ready to gain the `dance:` line.
