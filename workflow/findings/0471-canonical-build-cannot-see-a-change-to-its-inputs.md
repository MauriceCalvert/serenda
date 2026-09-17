---
id: 471
slug: canonical-build-cannot-see-a-change-to-its-inputs
severity: medium
disposition: open
scope: src/corpus/tools/canonical/canonical_currency.py, tools/corpus/canonical_build.py
rules: [L021]
blocked_by: []
---

# The smart corpus build reads CURRENT after its sources, catalogue or rule files change

## Problem

`build_canonical.cmd` decides what to rebuild from `canonical_currency.build_plan`. That function
compares each pass's latest `tDerivation` stamp with the pass's CODE version and nothing else
(`canonical_currency.py`, `build_plan`). None of the build's inputs is stamped:

- the source roster: a `.mid` added to, removed from or renamed in `E:\Music\midi\Bach`;
- a source file's content changed in place;
- `docs/Tier6_Reference/bach_catalogue.yaml` (movement titles, genres, keys, ordinals);
- the rule YAMLs the load and select passes read (`movement_rules.yaml`, `selection_rules.yaml`,
  `operator_pins.yaml`, `source_identity.yaml`, `gm_instruments.yaml`, `source_exclusions.yaml`).

With any of these changed and the code unchanged, the driver logs "CURRENT -- nothing to run", and
certify then fails: a roster change fails invariant 1, and a catalogue edit shows up only as the
invariants its new values happen to break. The failure is loud, so the corpus is never silently wrong.
But the documented operator procedure was wrong. The runbook, `build_canonical.cmd` and
`canonical_build.py` all said an in-place source edit was the ONLY change the stamps miss, so a plain
re-run after adding files looked like the right move. Those three texts were corrected on
`s/solo-cello` (2026-09-17) to name every input and to say: delete the DB, then rebuild.

## Repro

Measured 2026-09-17 against the live `corpus\canonical.db` (built 2026-08-03). Its stamps match the
code (load, quantise, select and decorate 2.0.0; interpret 3.0.0), so `build_plan` returns CURRENT.
The source folder now holds 17 `.mid` files the DB neither loaded nor refused: `bwv1007.mid` to
`bwv1012.mid` and 11 solo-violin sources. Eight paths the DB loaded are no longer on disk (the
arrangements moved to `E:\Music\midi\Bach_removed_arrangements`).

```
tools\corpus\build_canonical.cmd E:\Music\midi\Bach
```

This prints `corpus state: CURRENT`, then certify fails invariant 1.

## Fix sketch

Stamp the inputs next to the code versions. At load time, record a fingerprint of the roster
(basename, size and content hash per file, after exclusions) and a content hash of the catalogue and
of each rule YAML, in `tDerivation` or a sibling table. Have `build_plan` compare the fingerprint read
from disk with the stamped one. A different roster, source content or load-side rule means REBUILD;
a changed `selection_rules.yaml` or `operator_pins.yaml` could mean re-select only, if the chain is
ever split that way. Certify gains the matching invariant: the stamped fingerprint equals the one on
disk. Measure the hashing cost of about 1,900 sources first; the smart build is meant to be cheap to
run at any time.
