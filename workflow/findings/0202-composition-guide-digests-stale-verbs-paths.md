---
id: 0202
slug: composition-guide-digests-stale-verbs-paths
severity: low
disposition: open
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
