---
id: 0149
slug: instrument-profile-retired-per-voice-physical-facts
severity: medium
disposition: implemented
scope: brief / forces / checker / domain
rules: [A006, A007, A008]
blocked_by: []
---

# The scalar instrument_profile mislabels a consort and hoards physical facts

## Repro

Publish a florence (recorder_alto + viol_bass) minuet and read the `.brief`:

```
python tools/compose.py <brief with genre: minuet, ensemble: florence> --publish
```

The resolved `.brief` carried:

```yaml
instrument_profile:
  name: harpsichord      # <-- but the render is ensemble: florence
  max_leap: 12
  requires_rest: false   # <-- but voice 0 is a recorder (a wind: it breathes)
  breath_unit: null
ensemble: florence
forces: [recorder_alto, viol_bass]
```

Two faults:

1. **Mislabel.** `instrument_profile.name` was copied verbatim from the genre's
   hardcoded keyboard block (`minuet.yaml`) and never reconciled with the bound
   consort. The annotation header printed `Force: ensemble` beside
   `Instrument: harpsichord` — self-contradictory.
2. **Wrong home for physical facts.** `max_leap` / `requires_rest` / `breath_unit`
   were genre-authored keyboard defaults, identical across all 30 genres, and
   largely vestigial: `name` only labelled the header, `max_leap` was an unwired
   stylistic duplicate of `interval_vocabulary.max_leap_semitones`, and
   `requires_rest` / `breath_unit` were consumed nowhere. A recorder's breath
   requirement could never be expressed.

The scalar `InstrumentProfile` is a keyboard-era relic (A007 violation:
duplicated 30×; A006 violation: a genre carrying instrument physics). A consort
is a per-voice vector, so one scalar cannot describe recorder + viol.

## Resolution

Retired the scalar `InstrumentProfile` (operator ruling 2026-07-10: "real
per-instrument profile, full enforcement incl. breath rests"). The physical
facts now live where the instrument is, per voice:

- **Instrument YAML** — a wind actuator declares `requires_rest: true` +
  fraction-string `breath_unit` (all 16 wind instruments). The physical leap
  ceiling was already `actuators[].max_leap`.
- **Domain** — `Instrument` and `VoiceCapability` gained `requires_rest` /
  `breath_unit` (leap was already `physical_max_leap` / `VoiceCapability.max_leap`).
  Read from the actuator in `driver_capability._capability_fields`.
- **Breath enforcement** — `forces.breath.apply_breaths` (deterministic, A005;
  driver, before gate/writers) releases a note early to open a rest wherever a
  breathing voice overruns its `breath_unit`. Keyboards/strings are byte-identical.
- **Physical leap enforcement** — the checker's new `physical_leap` fault
  (`piece_checker_geometry`, keyed to `VoiceCapability.max_leap`) flags an
  unplayable leap. Inert on real instruments today (physical 12–24 ≥ affect 7);
  ships with a rejecting fixture.
- **Identity** — the annotation header's Instrument row now reads the binding
  (`_instrument`: ensemble name → forces consort → `harpsichord`), never a
  mislabel. The `.brief` no longer carries an `instrument_profile` block.
- **Docs** — grammar.md, domain.md, brief_resolver.md, playability.md §10,
  annotation.md, planner_architecture.md, subject_architecture.md and the Tier3
  example YAMLs updated in the same change.

Schema validator answers for the new fields (`_validate_breath`, rejecting
fixtures). Tests: `breath_test.py`, physical-leap fixtures in
`piece_checker_test.py`, breath-validation fixtures in `forces_playability_test.py`,
a consort-identity fixture in `annotation_build_test.py`. Ear-gated (breath is an
audible texture change): rendered to `D:\Downloads\minuet_florence_breath\` for
operator audition before merge.
