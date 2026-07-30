---
id: 0213
slug: composition-guide-diverged-from-its-generator-source
severity: medium
disposition: open
scope: tools/composition_guide, docs/Tier5_Guides/composition_guide.html
rules: [A003, A007]
blocked_by: []
---

# `composition_guide.html` and `digests.json` have diverged, each stale in the other's direction

`docs/Tier5_Guides/composition_guide.html` is a GENERATED artefact
(`tools/composition_guide/build.py` assembles it from `frag/*.html` +
`digests.json`). It has drifted from its source in **both directions**, so neither
file is currently authoritative and running the generator makes the guide worse.

## Repro

From a clean checkout at `master` (@c42e7ed):

```bash
python tools/composition_guide/build.py
git diff --stat docs/Tier5_Guides/composition_guide.html
```

Result: `104 insertions(+), 104 deletions(-)`. Inspect the diff and the rebuild is a
**regression** — it reverts current vocabulary to obsolete vocabulary:

| the rebuild writes (from `digests.json`) | the committed HTML has | what the code has |
|---|---|---|
| `grammar/verbs/ritornello/model.py` | `grammar/figures/ritornello/model.py` | `src/grammar/figures/` exists; `src/grammar/verbs/` does **not** |
| `build_sections` / `PlanSections` | `build_spans` / `PlanSpans` | `def build_spans` at `src/composition_model/base.py:213` |
| `ambitus` | `compass` | vocabulary.md governs; the guide's term links resolve |
| `forces:` | `instrumentation:` | — |

Verify the load-bearing one:

```bash
ls src/grammar/figures src/grammar/verbs      # figures exists, verbs does not
grep -n "def build_spans\|def build_sections" src/composition_model/base.py
```

So `digests.json` never received the verb→figure rename
(`workflow/completed/20260722-185708933704_rename-verb-figure-device-isa-grammar-fix-gestur.md`)
nor the `build_spans` / `compass` / `instrumentation` renames, while the committed
HTML did — meaning the HTML has been **hand-edited**, or generated from a
`digests.json` that was never committed.

Conversely `digests.json` *did* receive the corpus relocation
(`default_corpus()` → `<repo>/corpus`) that the committed HTML had not, which is how
this was found.

## Why it matters

- The guide is the operator-facing reference (`composer-guide-music4dummies`). Half of
  it now names paths and identifiers that do not exist.
- A generated file that cannot be regenerated is not generated — it is a second
  hand-maintained copy (A003/A007). Every future rename must be applied twice, and
  the next person who runs `build.py` silently reverts ~100 lines.
- `build.py` reports `MISSING (need creating): 0`, so nothing warns that the output
  disagrees with the tree.

## Not fixed here

The corpus-path pass (this branch) hand-edited the **single** stale line in the HTML
(`default_corpus()` → `<repo>/corpus`) and reverted the full rebuild, because
regenerating would have traded one correct line for ~100 wrong ones. That is a
deliberate stopgap and it deepens the divergence by one more hand-edit — recorded
here rather than left silent.

## Suggested resolution

1. Bring `digests.json` up to the current tree (verb→figure, `build_spans`/`PlanSpans`,
   `compass`, `instrumentation`, plus any other rename since it was last touched) —
   `digests.json` is the source, so it wins by construction.
2. Regenerate and diff against the committed HTML; every remaining difference is
   either a further `digests.json` gap or a hand-edit to fold back into a fragment.
3. Add a falsifiable guard so this cannot recur silently: a check that rebuilding
   produces no diff, or that every `<repo>`-relative path named in `digests.json`
   exists on disk. The second is cheap and would have caught
   `grammar/verbs/ritornello/model.py` immediately.
