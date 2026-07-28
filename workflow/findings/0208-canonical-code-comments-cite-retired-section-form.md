---
id: 208
slug: canonical-code-comments-cite-retired-section-form
severity: low
disposition: open
scope: gestures/tools/canonical
rules: []
blocked_by: []
---

# Canonical code comments cite spec/design sections in the retired `Sn` form

## Repro

```bash
grep -rn "\bS[0-9]" --include="*.py" --include="*.yaml" --include="*.cmd" gestures/tools/canonical gestures/tests
```

107 occurrences across the canonical build code, its yaml rule files and the test
battery — `spec S8`, `S10.5`, `design S7`, `(S14)` and so on.

## Why it is wrong

The two canonical-corpus documents retired the `Sn` citation form on 2026-07-28: a
section of the spec is now `SPEC §n`, a section of the population design `POP §n`, and
an invariant `inv n`. Both documents state that convention in their Ownership block.
A reader following `S8` from a docstring finds no heading of that name in either file.

The `canonical_corpus_spec.md Sn` form — filename-qualified, so unambiguous — was
already swept to `section n` in the same commit that landed the convention. The residue
is the unqualified form.

## Why it was not fixed in that commit

The residue is **not** mechanically substitutable. Some occurrences name spec sections
(`spec S8`), some name the population design's own sections (`design S7`), and many are
bare (`S14`) with the target implied by context. A blind rewrite would point a third of
them at the wrong document — worse than the current, visibly-stale form.

## Fix

Read each site, resolve it to `SPEC section n` or `POP section n` (ASCII in code — the
`§` glyph stays out of source), and fix the several that turn out to cite a section
whose content has since moved between the two documents. One pass, one commit, then
`python -m pytest gestures/tests/canonical_*.py` to prove nothing that asserts on a
message text broke (today nothing does).
