---
id: 0282
slug: prelude-named-modules-must-be-renamed-for-their-technique
severity: medium
disposition: open
scope: src/common/constants_prelude.py, src/analysis/proof/prelude_pin.py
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

## 2026-08-15 -- SCOPE REPOINTED: four of the six are gone, and the Form rename already landed

The `scope:` line named two modules that no longer exist and a genre file that has been renamed, so
the finding overstated its remaining work by a wide margin. The table above is left verbatim as the
record of the six modules as they stood; here is the state today, checked file by file:

| module (as filed) | state today |
|---|---|
| `composition_model/prelude_arch.py` | **deleted, not renamed** -- `composition_model/__init__.py` records it among seven Form families excised under `vm_implementation.md` D3 |
| `composition_model/prelude_derivation.py` | **deleted**, same excision |
| `figuration/fortspinnung/prelude.py` | **deleted by #0280**, as this finding predicted |
| `figuration/fortspinnung/full_prelude.py` | **deleted by #0280**, same |
| `common/constants_prelude.py` | **LIVE.** One importer: `planner/harmonic_grammar.py` |
| `analysis/proof/prelude_pin.py` | **LIVE.** One importer: `tools/analysis/analysis_engine.py` |

**The identifier half of the rename is also already done.** This finding's §*M009 governs the
identifiers too* asks for `form: prelude_arch` and the `MODELS` key to change with the module. They
did: the `MODELS` registry carries no prelude key, and the genre now declares
`form: device_schedule`. `PreludeArchModel` / `PreludeDerivationModel` no longer exist. The genre
file `wtc_prelude.yaml` is now `data/genres/prelude.yaml` -- which is fine and needs no further
action, because this finding's own ruling is that **a genre may keep its musical name**; it is
dropped from scope for that reason, not because it was renamed.

**So the remaining work is two modules**, both still genre-named against M009, and neither is a Form:
`constants_prelude.py` (the arch geometry it was named for is deleted -- what `harmonic_grammar.py`
still imports from it should be established before naming it) and `prelude_pin.py` (the pinned-cell
divergence study). Each has exactly one importer, so the blast radius is now small.

The §*Naming is the judgement* rule stands unchanged: propose the names and have them ruled; do not
inherit a guess from this finding. The §*Blast radius* warning about `prelude_arch_test.py` is now
moot -- the model it warned you not to confuse is gone -- but check for orphaned tests of the four
deleted modules while you are here.

Disposition unchanged (**open**), on those two modules.

## Resolution

<!-- Fill on completion. -->
