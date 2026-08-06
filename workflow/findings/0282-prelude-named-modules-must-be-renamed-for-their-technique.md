---
id: 0282
slug: prelude-named-modules-must-be-renamed-for-their-technique
severity: medium
disposition: open
scope: src/composition_model/prelude_arch.py, src/composition_model/prelude_derivation.py, src/common/constants_prelude.py, src/analysis/proof/prelude_pin.py, data/genres/wtc_prelude.yaml
rules: [M009, A007]
blocked_by: []
---

# `prelude*.py` names a genre; rename each module for its technique

**Operator ruling 2026-08-06 (M009): no module is named for a genre.** `prelude` is a genre — it is
never an `idiom:` nor a `form:` in any genre file, and every genre calling itself a prelude declares
`idiom: broken_chord`. The technique is `broken_chord`; `prelude` names the piece.

This is the only conversion M009 requires. `arioso*.py` was examined and **cleared** — three genres
declare `idiom: arioso`, so it passes the criterion (see #0281).

## Repro

```
grep -rE "^(idiom|form):\s+prelude\b" data/genres/*.yaml     # no output: prelude is neither
grep -hE "^idiom:" data/genres/prelude*.yaml data/genres/wtc_prelude.yaml   # all broken_chord
ls src/**/prelude*.py src/common/constants_prelude.py
```

## The six modules, and what each actually is

| module | what it really names | note |
|---|---|---|
| `composition_model/prelude_arch.py` | a **phase-bank arch** — one invariant cell through HEAD → SPIN → GATHER → PEDAL over a single tonic-anchored arch | the model's own docstring says exactly this |
| `composition_model/prelude_derivation.py` | a **derivation ledger** — borrow and transform previous ideas, per-bar, with memory (ruling 2026-07-21) | also unrouted, see #0281's related list and `planner_authority_specs.md` §17, the *"no genre and no test"* item |
| `common/constants_prelude.py` | the **phase-bank arch's** bar budgets and harmonic stations | docstring opens "Normative WTC-prelude arch geometry"; it is the arch's geometry, not a genre's |
| `analysis/proof/prelude_pin.py` | the **pinned-cell divergence study** for that arch | pins one corpus movement's opening cell through the `GestureVocab` port |
| `figuration/fortspinnung/prelude.py` | the tower's per-step executor | **deleted by #0280** — do not rename it, it is going |
| `figuration/fortspinnung/full_prelude.py` | the tower's piece-scale planner | **deleted by #0280** — same |

**So the real work is four modules, not six.** Sequence this after #0280 or the last two are renamed
and then deleted.

## M009 governs the identifiers too, not only the filenames

The law is explicit that `form:` values and registry keys are code-side identifiers. So the rename
reaches further than `git mv`:

- `form: prelude_arch` in `data/genres/wtc_prelude.yaml` and the `MODELS` key in
  `composition_model/__init__.py` — the Form's name changes with its module.
- `prelude_derivation` likewise, including its entries in `formal_planner._LENGTH_DEBT_MODELS`,
  `_FORM_DEFAULT_MIN_BARS` and `_FORM_DEFAULT_BARS_RANGE`.
- `PreludeArchModel` / `PreludeDerivationModel` class names.
- The genre file `wtc_prelude.yaml` itself may keep its name — **it is a genre, and genres are
  allowed to be called preludes.** That is the whole point of the law: the genre keeps the musical
  name, the code takes the technical one.

## Naming is the judgement, and it is not mine to pre-empt

This finding deliberately does not fix the new names. `phase_bank_arch` / `derivation_ledger` are the
obvious readings of the two docstrings, but a name is a vocabulary act — `vocabulary.md` wins every
terminology disagreement, and whoever executes this should propose the names and have them ruled
rather than inherit a guess from a finding. What IS fixed is that the names must be technical and
must satisfy M009.

## Blast radius

`prelude_voicing_test.py` and its 15 siblings are **tower** tests and belong to #0280, not here —
only `prelude_arch_form_test.py` (the real Form) and `prelude_derivation_test.py` follow these
renames. **Beware the trap #0280 records: `prelude_arch_test.py` tests the TOWER's arch, not the
`prelude_arch` model.** Trace imports; do not rename by filename.

`planner_authority_specs.md` names both models in §4.2's debt set, §4.2's case-(b) list and §12's
ownership map. Those references move with the rename, in the same commit (doc drift is a defect).

## Related

- #0281 — M009's checker and technique registry; land it first if all three are done in sequence, so
  this conversion has something that can prove it worked.
- #0280 — deletes two of the six modules outright.

## Resolution

<!-- Fill on completion. -->
