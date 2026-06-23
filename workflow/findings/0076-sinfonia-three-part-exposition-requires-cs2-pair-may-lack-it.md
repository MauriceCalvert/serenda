---
id: 76
slug: sinfonia-three-part-exposition-requires-cs2-pair-may-lack-it
severity: high
scope: exordium/exordium_recipe, subject_generator
rules: [D008, D010]
blocked_by: []
disposition: open
---

# Sinfonia `three_part_exposition` aborts when the pair has no second counter-subject

## Origin

Found 2026-06-23 by the joint-3 tractability spike, which composes the
sinfonia across many seeds (`tools/tractability_spike.py`). Of seeds
`[42, 13, 7, 1, 2, 3, 100, 200]`, **three (7, 2, 100) abort compose** with:

```
AssertionError: recipe uses counter_subject_2 but the pair has no second
counter-subject (cs2 is generated only for voice_count >= 3)
```

raised at `src/exordium/exordium_recipe.py:169` (`resolve_material`, the
`counter_subject_2` branch). The genre `sinfonia` declares
`exordium: three_part_exposition`, whose recipe states `counter_subject_2`
for the third voice; but the generated subject pair sometimes has
`cs2_degrees is None`, so the recipe assertion fires and the whole piece
fails. Roughly **a third of seeds cannot compose a sinfonia.**

## Repro

```
python tools/compose_cli.py briefs/sinfonia_probe.yaml --seed 7 --mechanical
```

(seed 42 succeeds; 7 / 2 / 100 fail). The probe brief is otherwise the
ratified sinfonia (operator-approved by ear on seed 42, 2026-06-23).

## Diagnosis (to confirm at fix time)

The contract between the Form axis (pair generation) and the exordium recipe
is not enforced end to end: `three_part_exposition` *requires* a `cs2`, but
`generate_pair` for `voice_count >= 3` does not *guarantee* one — some seeds
produce a piece-clean pair with `cs2 is None`. Either the pair gate must
guarantee `cs2` whenever the genre's recipe needs it (fix at source, D010),
or the recipe must be feasible without `cs2`. A downstream "skip the third
voice" patch is illegal (D008) — the third voice silent in the exposition is
exactly the regression `three_part_exposition` was built to remove.

## Why it slipped the audition

The audition (2026-06-23, operator) was seed 42, which happens to carry a
`cs2`. The defect is seed-dependent, so a single-seed ear check cannot see
it; only a multi-seed sweep does.

## Acceptance

Every seed that yields a piece-clean three-voice pair composes a sinfonia
(no `cs2`-missing abort), with the third voice entering in the exposition.
Ships with a fixture: a seed currently in the failing set must compose green.
