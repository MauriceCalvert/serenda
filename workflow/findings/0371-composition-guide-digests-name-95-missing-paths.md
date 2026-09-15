---
id: 371
slug: composition-guide-digests-name-95-missing-paths
severity: low
disposition: implemented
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

## Resolution

Implemented 2026-09-15 on `s/pitch-tables-guide`. Both guard checks are green; the guide was
rebuilt with `build.py` (0 missing glossary slugs), never hand-edited.

The stale paths were 96, not 95: the 95 declared ones plus 1 cited inside an idioms `detail`.
By class, 23 repointed and 73 dropped:

- **M010 genre cull** (ca21c0b0) — 52 `data/genres/*.yaml` entries: genres 42, surface 3, idioms 3,
  harmony 3, grammar-figures 1. 51 dropped; `wtc_prelude.yaml` repointed to `prelude_arch.yaml`
  (the restored phase-bank genre: same occasion, Form and phase list).
- **device_schedule prefix rename** (753bf89f) — 16 entries: devices 12, grammar-figures 4. All
  repointed to `device_schedule_<name>.py` (pure renames), with the bare basenames in the devices
  prose and table.
- **FigurationModel and the figuration package** (ea2e17f3, eef62753) — 17 entries: figuration 11,
  idioms 4, forms 1, harmony 1. 5 repointed to real successors: `_emit.py` → `emission/emit.py`,
  `figuration_spun_cell.py` → `realizer/spun_cell.py`, `figuration_renderer.py` →
  `realizer/realize_spun_delegate.py` (twice; it took `_SPUN_FAMILIES`), and in idioms only
  `composition_model/figuration.py` → `planner/figuration_span_plan.py` (the span tiler lifted out
  of it). 12 dropped: melody_core, the fortspinnung tower,
  `idiom_fingerprint.py`, `full_prelude.py`, and `composition_model/figuration.py` where forms and
  harmony documented the Form itself.
- **Excised Form families** (eef62753) — 6 in forms: `fortspinnung`, `fortspinnung_model`,
  `periodic_arioso`, `variation`, `sectional`, `dialogue_model`. Dropped.
- **OLD kopfmotiv engine** (128812bf) — 2 in exordia: `exordium_writer_cli.py` and its tools entry.
  Dropped.
- **Docs** — 3 in mining: `samples/README.md` → `corpus/samples/README.md` (moved at 0774e596);
  `gesture_extraction.md` and `device_analyser.md` dropped (archived at a8612087).

The content documenting the same excised things went with them, in 15 of the 16 digest sections
and 13 frags: rows, examples, musical terms and prose for the culled presets, the six Form families,
the ritornello Form (cut entire at 76c3e711, whose guide prose had survived), the budget
figure-family renderer, melody_core, the fortspinnung tower, the kopfmotiv head-gesture vocabulary
(`09_subjects.html`) and the exordium listening demo. CLI examples on culled genres were dropped,
or switched to a live genre checked to show the same point. The live `prelude` row, which still
read `form figuration / idiom broken_chord`, now states `prelude.yaml`'s own triple.

Staleness that is not an excision — live Forms, presets and consorts the guide never lists,
renamed identifiers, facts that changed — was recorded, not fixed: #0374 (the guide) and #0375
(the excision leftovers in code and data).
