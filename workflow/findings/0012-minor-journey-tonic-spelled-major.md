---
id: 0012
slug: minor-journey-tonic-spelled-major
severity: high
disposition: implemented
scope: brief/brief_resolver.py
rules: [L009, L017]
blocked_by: []
---

# Minor-key journeys spell their tonic areas in the parallel MAJOR

## Repro

`python tools/compose_cli.py briefs/v1_2_klage_am.yaml --seed 99 --out
output/_m3_smoke` (first minor composition, v1.2 M3). The trace
shows:

```
L1 KeyJourney: A@1 C@13 Em@17 Dm@22 A@27
L2 Cadence bar 12 A PAC
```

Home key "Am", but every tonic area resolves to "A" — the parallel
major. The exposition still sounds minor only because the exordium
renders from `pair.home_key`; the bar-12 PAC, the HarmonicGrid's
tonic-area slots, and the entire tonic return (bars 27-34) are
stamped in A MAJOR (C#, F#, G# as naturals).

## Cause

`brief_resolver` builds the journey labels mode-blind:
`exposition_labels = ["I", "V"]` (or `["I", "I"]`) and
`journey_labels = exposition_labels + dev_journey + ["I"]`.
`key_journey_resolver.ROMAN_OFFSETS` correctly distinguishes "I"
(major tonic) from "i" (minor tonic), so the hardcoded uppercase
labels resolve a minor brief's tonic areas to the major key. The
development labels were already mode-aware
(`development_journey_minor`); only the tonic/exposition labels were
not. No v1/v1_1 batch composed in minor, so this never surfaced.

## Resolution

Exposition and return labels are now mode-aware: minor briefs use
`["i", "v"]` / `["i", "i"]` and a `"i"` return. Regression test:
`tests/brief_resolver_test.py::check_minor_brief_journey_keeps_minor_tonic`.
