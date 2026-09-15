---
id: 371
slug: composition-guide-digests-name-95-missing-paths
severity: low
disposition: open
scope: tools.composition_guide
rules: [E007]
blocked_by: []
---

## Problem

`tests/composition_guide_paths_test.py` is red on `master` (both checks): `tools/composition_guide/digests.json`
names **95 repo paths that no longer exist**, so the Composer's Guide
(`docs/Tier5_Guides/composition_guide.html`, generated from that digest) points readers at
deleted files. Nothing reports it because the guard is in no targeted set anyone runs at a gate.

The first entries show the classes: genres removed from the curated roster
(`data/genres/continuo.yaml`, `arioso.yaml`, `siciliano.yaml`, `allemande.yaml`, `aria.yaml`,
`bwv1054.yaml`, `canzona.yaml`, `capriccio.yaml`, …) and the deleted figuration package
(`src/figuration/idiom_fingerprint.py`, `src/figuration/figuration_renderer.py`,
`src/composition_model/figuration.py`). The 2026-09-14 uncompleted-work survey recorded the
guide as "in sync" with its digest — it compared the HTML to the digest, never the digest to the
tree.

## Repro

```
.venv\Scripts\python.exe -m pytest -q -p no:cacheprovider tests/composition_guide_paths_test.py
```

Two failures, `check_every_declared_path_exists` (95 paths) and
`check_every_path_cited_in_a_detail_exists`. Identical on `master` at `732eb5f2` and on
`s/sfz-rebuild-keypc` — surfaced there, not caused (that branch changed one identifier in the
digest, no path).

## Why its own session

The digest is hand-harvested: its README forbids repointing by substitution ("a rename often moves
the basename too"). Each of the 95 needs a decision — repoint to the successor, or drop the entry
because the thing it described was excised (M010 roster curation, the VM migration) — made by
reading the tree, then a rebuild with `tools/composition_guide/build.py`.
