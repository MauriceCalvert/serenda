---
id: 0213
slug: composition-guide-diverged-from-its-generator-source
severity: medium
disposition: implemented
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

## Resolution

`digests.json` and `frag/*.html` brought up to the current tree; the guide is
regenerated from them and is once again reproducible with
`python tools/composition_guide/build.py`.

**digests.json** — 31 declared `source_files` pointed at files that do not exist; all
31 resolved against the tree, not guessed:

- `verb -> figure` (the dominant family). Applied with guards so `reverb` and
  `verbatim` survive: `(?<!re)(?<![A-Za-z])verb(?!atim)`. One pass fixes the paths
  (`grammar/verbs/` → `grammar/figures/`, `verbs_b.py` → `figures_b.py`,
  `verb_registry.py` → `figure_registry.py`, `verb_isa.py` → `figure_isa.py`,
  `verb_recipes.yaml` → `figure_recipes.yaml`) and the prose together. All-caps
  `VERB (device analyser category)` needed its own pass.
- `V.<figure>` → `F.<figure>` for the nine mined primitives only. A bare `V.` is the
  harmonic dominant ("ends open on V.") and was left alone.
- `74c4d55` (section→span, ambitus→compass, forces→instrumentation), applied
  **identifier-scoped**: `build_sections`→`build_spans`, `PlanSections`→`PlanSpans`,
  `section_boundar*`→`span_boundar*`, `_SECTION_IDIOMS`→`_SPAN_IDIOMS`,
  `exordium_section`→`exordium_span`, `piece_checker_sections`→`piece_checker_spans`,
  R016's "section end"→"span end". `sectional` / `SectionalModel` (the Sectional
  FORM), this file's own `section_id` key, and `enforces` are untouched.
- `src/episode/section_builder.py` was **deleted** in `cdb574e` (dead-code sweep),
  not renamed — the entry is dropped rather than repointed.
- `"analysis/…"` → `"src/analysis/…"` (import-root collapse). The `gestures/` →
  `src/corpus/` moves were already correct in this file; only the HTML lacked them.

**fragments** — carried the same staleness, including the `@@TABLE grammar-verbs@@`
directive that keys into the JSON. Nine rewritten.

**One over-broad rule of mine, caught and reverted.** A blanket `ambitus`→`compass`
is WRONG: `vocabulary.md` §6 keeps compass / ambitus / tessitura / register as four
distinct terms and `ambitus.html` still exists. `74c4d55` renamed identifiers, not the
vocabulary. Three occurrences, judged individually: a glosslink whose text said
"compass" while its href pointed at `ambitus.html` (mismatched — href corrected); the
consorts glossary strip, which legitimately lists both (compass added beside ambitus,
matching what the HTML already rendered); and the voice-overlap assertion, which
`vocabulary.md:94` explicitly calls a compass overlap "(not 'ambitus')" — changed.

**Result.** The rebuild's 104-line regression is gone. 22 lines still differ from the
previously committed HTML and every one is the rebuild being *more* correct: the
`analysis/`→`src/analysis/` and `gestures/`→`src/corpus/` path updates the HTML never
received, plus `F.turn`, `_SPAN_IDIOMS` and R016's "span end" — each verified against
the code (`sectional.py:69`, `constants_cadence.py:85`, `piece_checker_spans.py:16`).

**Guard shipped** — `tests/composition_guide_paths_test.py`. Asserts every path named
in `source_files` and in table entry names exists on disk. Proven falsifiable two
ways: it FAILS against the pre-fix `digests.json` (naming
`src/grammar/verbs/ritornello/verb_registry.py` and the rest), and it ships reject
fixtures for the extractor itself — one of which caught a real flaw during
development, where `arioso.yaml/continuo.yaml` (prose) was being looked up as a path.
The discriminator is now that a real path's first segment carries no file extension;
deliberately not a whitelist of current top-level directories, since flagging a path
under a directory that no longer exists is the entire point.

**Known limit, stated not implied.** A stale *identifier* (`build_spans`,
`F.arpeggio`) is not mechanically detectable this way and still depends on review.
Only paths are guarded.
