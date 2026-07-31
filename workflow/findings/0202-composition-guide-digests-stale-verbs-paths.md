---
id: 0202
slug: composition-guide-digests-stale-verbs-paths
severity: low
disposition: implemented
scope: tools/composition_guide
rules: []
blocked_by: []
---

# The Composer's Guide cites `src/grammar/verbs/`, a tree that no longer exists

## Repro

```bash
grep -c 'grammar/verbs/' tools/composition_guide/digests.json   # 14
ls src/grammar/verbs                                            # No such file or directory
```

`tools/composition_guide/digests.json` is the harvested reference-table data the guide build
draws on (`tools/composition_guide/README.md`: "harvested from a read of `src/`, `data/`,
`docs/Tier1-6`"). Fourteen of its `file` and `detail` entries name paths under
`src/grammar/verbs/`, which was renamed to `src/grammar/figures/` on 2026-07-22 (`49c1b72`,
*refactor(grammar): rename verb→figure*).

The staleness reaches the published artefact: `build.py` expands the digest data into
`docs/Tier5_Guides/composition_guide.html`, so the operator-facing guide points readers at
paths that cannot be opened. Example entry:

```
"detail": "RitornelloModel (grammar/verbs/ritornello/model.py). Stateless: plan_spine/
           build_sections/render_body each re-derive the identical RitornelloPlan ..."
```

That one is now doubly stale: the directory moved in July, and the basename moved again under
#0197 (`model.py` → `ritornello_model.py`).

## Impact

Low. The guide is a reading aid, not a build input — nothing fails, and no generated music is
affected. The cost is that a reader following a cited path finds nothing and has to re-derive
where the code went, which is exactly the navigation the guide exists to spare them.

## Why it is not a mechanical fix

`digests.json` is **hand-harvested, not generated from `src/`**. `build.py` reads it as data;
there is no extractor to re-run. A correct repair means re-reading the fourteen entries and
resolving where each item actually lives now — several moved to differently-named modules, not
just a differently-named parent — and the `detail` prose alongside each path may have drifted
too. Blind path substitution (`verbs` → `figures`) would fix the directory and silently keep any
wrong basename, which is worse than a path that is visibly broken.

The honest scope is: re-harvest the ritornello/grammar entries against the current tree, then
rebuild the guide (`python tools/composition_guide/build.py`) and confirm the HTML no longer
cites a nonexistent path.

## Provenance

Found 2026-07-28 while fixing #0197. Not caused by that work — the references predate it, and
#0197's own rename only deepens one of them. Filed rather than fixed in place because the repair
is a re-harvest of hand-authored data, not a rename repoint, and does not belong in an M006
commit.

## Resolution (2026-08-01)

### What the finding got wrong

The headline repro is **stale**: `grep -c 'grammar/verbs/' tools/composition_guide/digests.json`
returns **0**, not 14. #0213 (`ea36688d`, *fix(guide): bring digests.json + fragments current*)
already swept the `verbs`->`figures` parent. What it did NOT sweep is the thing this finding
predicted would survive a blind substitution: the **basename**. `forms.table[12].detail` still
read `RitornelloModel (grammar/figures/ritornello/model.py)` — right directory, dead file, since
#0197 renamed the module to `ritornello_model.py`. So the finding's diagnosis was right and its
measurement was out of date; the exemplar it quotes is exactly the one that outlived the sweep.

The staleness had also **spread past the ritornello entries**, into classes the finding does not
name at all. Re-measured against the current tree, `tests/composition_guide_paths_test.py` was
RED on 8 list-register paths (the falsifying run):

    [exordia] src/exordium/exordium_checker.py        -> tools/exordium/exordium_checker.py
    [exordia] src/exordium/exordium_all_keys.py       -> tools/exordium/exordium_all_keys.py
    [mining]  src/analysis/io/worksets.py     (x2)    -> DELETED; successor src/analysis/io/selection.py
    [mining]  src/corpus/run_extract_vocab.py (x2)    -> tools/corpus/run_extract_vocab.py
    [mining]  src/analysis/worksets/telemann_fantaisie.yaml -> DELETED, no successor
    [mining]  src/analysis/worksets/bach_concerto.yaml      -> DELETED, no successor

A second thing the finding could not have known: `docs/Tier5_Guides/composition_guide.html` had
been **hand-edited** in `8de42a03` (two rows sed'd from `src/corpus/...` to `tools/corpus/...`)
without touching `digests.json`. The generator's inputs and its output were drifting in opposite
directions again, and a rebuild would have silently reverted those two rows. Fixing the digest
was therefore a precondition of rebuilding at all.

### What was done

Re-harvested by READING the current tree, not by substituting:

- **exordia** — `exordium_checker.py` and `exordium_all_keys.py` moved to `tools/exordium/`
  under A010 (no `__main__` under `src/`); added `tools/exordium/exordium_writer_cli_entry.py`.
  The two `python -m src.exordium.…` invocations in `how_to_use`/`overview` are dead (A010 moved
  the argv half out) and now name the `tools/exordium/` scripts.
- **mining** — the work-set API is GONE, not renamed (deleted 2026-07-30; two descriptors pinned
  raw `bach.db` piece ids). Rows `Workset` / `select_workset` / `index_patterns` / `tiebreak` /
  `named_token` described a deleted API in the PUBLISHED guide; they are replaced by the Slice
  API actually in `src/analysis/io/selection.py` (`Slice`, `select_movements`, the
  `--catalog/--numbers/--ordinals` and `--genre/--work-genre` addresses, `coverage_note`, and the
  retired tiebreak recorded as retired). The `corpus_reader.py` row no longer claims to be "the
  single analysis-grade DB reader" — there are two readers behind `reader.py:load_any`.
- **paths and invocations** — `src/corpus/run_extract_vocab.py` -> `tools/corpus/…`;
  `tools/ensure_vpiece.py` -> `tools/corpus/ensure_vpiece_cli.py`; the `build_samples` row keeps
  the library module and names `tools/corpus/build_samples_cli.py` as its entry point; every
  `PYTHONPATH=` prefix and `python -m analysis.…` invocation replaced (the per-checkout editable
  install provides the import root).
- **details** — `grammar/figures/ritornello/model.py` -> `ritornello_model.py`;
  `fortspinnung/full_prelude.py` -> `figuration/fortspinnung/full_prelude.py`.
- **guard widened** — the checker read only `source_files` and table `name`s, i.e. it was
  structurally blind to the register this finding was filed on. It now also scans table/example
  `detail` prose. A `detail` writes a module relative to the import root (`common/domain.py`
  means `src/common/domain.py`), so a cited path resolves under either root; free prose
  (`overview`, `how_to_use`, `notes_for_author`) stays unscanned because three
  `notes_for_author` entries deliberately QUOTE nonexistent paths to flag a stale Tier-3/4 spec,
  and scanning them would turn a correct annotation into a permanent failure.
- **rebuilt** `docs/Tier5_Guides/composition_guide.html` via `tools/composition_guide/build.py`.
  A token scan over the published HTML went from 2 missing paths (of 49) to 0 (of 53).
- `tools/composition_guide/README.md` now records that the digests are hand-harvested, that the
  guard exists and what it can and cannot see, and that the HTML must never be hand-edited.

### How the reject fixtures were proven

Both halves were run against the PRE-FIX `digests.json` (`git show HEAD:…`), not merely against
a fabricated blob:

- the list-register check flagged the 8 paths listed above (this was the falsifying run that
  opened the work; after the re-harvest it is green);
- the new `detail` check flagged exactly 2 — `('forms', 'grammar/figures/ritornello/model.py')`
  and `('idioms', 'fortspinnung/full_prelude.py')` — and the old extraction (`_declared_paths`)
  returns NOTHING for that same planted entry. That pair of results is the honest proof: the
  widening is load-bearing rather than decorative, because the narrow guard provably cannot see
  the register #0202 was filed on.
- `check_the_detail_guard_rejects_the_pre_fix_ritornello_path` replays that exact pre-fix string
  as a fixture, and asserts both halves (narrow blind, widened flags).
- `check_the_detail_guard_accepts_house_style_and_ignores_prose_pairs` pins the two ways the
  widened guard could be useless instead of wrong: rejecting the import-root-relative spelling
  every `detail` uses, or mistaking a slash-joined filename pair (`cells.yaml/skeletons.yaml`)
  for a path.

### Deliberately NOT done

- `tools/composition_guide/frag/21_mining.html` still describes a *workset* and calls the miner
  "the `gestures/` pipeline", a root that the import-root collapse removed. Fragments were
  outside this change's file set; the guard cannot catch either (both are bare directory names,
  not paths with an extension). Worth a follow-up finding.
- `docs/Tier3_Design/exordium_design.md` cites `tools/exordium_checker.py` and
  `tools/exordium_all_keys.py`, both missing the `exordium/` segment; and
  `tools/corpus/run_extract_vocab.py`'s own docstring still shows a `PYTHONPATH=.` invocation
  (#0214 covers the tools/ scripts). Both outside this file set.
- `build.py` was not touched: its docstring is itself stale (it claims fragments live in
  `scratchpad/frag/` and that it emits to `D:/projects/Barok/music4dummies/`), but the module is
  117 statements and any edit would have to bring it under the M008 cap.
