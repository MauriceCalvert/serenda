---
id: 440
slug: affect-fields-parsed-and-read-by-nothing
severity: low
disposition: open
scope: brief, data.rhetoric
rules: []
blocked_by: []
---

## Problem

Four affect fields are parsed, validated and carried onto the `ResolvedBrief`, and nothing reads them
after that. They are `contour`, `notes_per_bar`, `sequenceability_weight` and the whole
`interval_vocabulary` block (`step_bias`, `max_leap_semitones`, `ascending_bias`, `chromaticism`,
`min_characteristic_leap_semitones`).

Their one read is `brief_dump`'s `asdict` into the `.brief`. That is the same state `codetta` was in
before #0375 retired it.

The affect files and their docs still say these fields shape the music. For example, the affects readme
calls `notes_per_bar` "the subject/figure density band" and `step_bias` "how strongly the line prefers
steps over leaps". Their consumers went with the kopfmotiv engine (`128812bf`) and the joint subject path
(SG Session 4, see #0419).

- `harmonic_grammar_campaign.md` already records `interval_vocabulary.chromaticism` as a dead field.
- `subject_dcp_brief.py` still sets all four. Its docstring calls `contour`, `notes_per_bar` and
  `interval_vocabulary` "search-DOMAIN bounds", which nothing now reads, and already lists
  `sequenceability_weight` as an inert placeholder.

The other affect fields are live: `mode` and `key_set` (the journey), `tempo_term` (the bpm),
`rhythmic_archetype` (`composition_model/base.py`) and `default_tension_curve` (the arc).

Found by #0397 while enumerating every affect reader. #0397 closed the affect key set, so these keys
stay legal because the parser reads them. Whether they should exist is a separate question.

## Repro

```
git grep -n -E "\.(contour|notes_per_bar|sequenceability_weight|interval_vocabulary)\b" -- src tools ":!tools/lab"
```

The only hits are the threading in `brief_resolver.py`, the validation in `brief_resolver_affect.py`, and
unrelated same-named attributes: `analysis/form` windows, `realizer` recipes and corpus decoration rows.
No planner, realizer or checker reads any of the four off a brief. The `.brief` dump is the only output
they reach.

## Why its own session

This needs an operator ruling, as #0375's inert knobs did: **retire** them (the eight affect files, the
`ResolvedBrief` and `AffectResolution` fields, `IntervalVocabulary`, `subject_dcp_brief`, the DTO
builders, `grammar.md`, the affects readme and the guide), or **wire** one to a live generator.
Retiring them changes the `.brief` output and several test fixtures. It is unrelated to closing the key
set.
