---
id: 0185
slug: rename-verb-to-figure
severity: low
disposition: implemented
scope: src, data/grammars, analysis, docs
rules: [A007]
blocked_by: []
---

# Rename B: the grammar-action `verb` → `figure` (device-ISA / mined tokens)

Per `d:\downloads\rename.md` §B and `vocabulary.md` §7: "verb" is DROPPED as a term; the
code's mined / device-ISA verb tokens are **figures** (a figure realises a harmonic slot
as notes). Operator scope decision (2026-07-22): do `verb → figure` now; **defer
`treatment → transform`** to the engine-unification (only 4 of 8 treatments are true
material-transforms; the rest are voice-config recipes — not a rename, see §7).

## Resolution

Renamed the grammar-action `verb` concept to `figure` across the device-ISA, the data
recipes, the mining harness, and docs; verified byte-identical on the mechanical outputs.

### What changed (verb → figure)

- **Opcode namespace** `V.` → `F.`: `V.subject`/`V.arpeggio`/`V.scale`/`V.hold`/
  `V.suspension`/`V.trill`/`V.osc_axis` → `F.*`, in the data recipes, the runtime
  string constants (`_PEDAL_RUNNER_VERB = "V.arpeggio"` → figure), and the trace leaves.
- **Data contract**: `data/grammars/device_schedule/base_recipes.yaml` +
  `verb_recipes.yaml → figure_recipes.yaml`: the `verbs:` opcode-table key → `figures:`,
  `bass_verb:` → `bass_figure:`, all `expands: {V.subject: …}` → `{F.subject: …}`; the
  loader assert `{"verbs","devices","rules"}` → `{"figures",…}`.
- **Engine**: `src/device_schedule/verb_isa.py`/`verb_schedule.py` → `figure_*`;
  `MinedVerbRecipe`→`MinedFigureRecipe`, `VerbRecipe`→`FigureRecipe`, `realize_verb`,
  `known_verbs`, `bar_verb`, `verb_schedule`, etc. → `figure_*`.
- **Grammar package**: `src/grammar/verbs/` → `src/grammar/figures/`
  (`verbs_{b,chain,episode,solo,tutti,walkup}.py` → `figures_*`, `verb_registry.py` →
  `figure_registry.py`).
- **Analysis mining harness** (offline; no compose effect): `analysis/device/verb_*` and
  `analysis/gesture/*verbs*` → `figure_*` (detect_figures, mine_figure_recipes,
  figure_shapes, figure_gates, figure_measure, …) + their tests + doc.
- **Docs**: 19 Tier 2–5 docs aligned; `vocabulary.md` §7 note updated (rename landed).

## What was deliberately NOT renamed

- `reverb` / `ReaVerb` (audio), `verbatim` (English), `overbeaming` (notation) —
  guarded by lookbehind/lookahead.
- `render_verb` in `src/mix/reaper_host.py` — the **REAPER render command**
  (`-renderproject`), an English command verb, not a grammar figure. (Reverted after the
  sweep caught it; verified consistent with `reaper.yaml` + `tools/reaper_render.py`.)
- The Roman numeral **V** (dominant) — the `V.<opcode>` rename used opcode-specific
  regex, so `V.`-as-dominant in harmony prose/tests was untouched.
- `gestures/research/prove_*.py` gesture-verb research prototypes (separate tree).
- `src/composition_model/sectional.py` etc. are unrelated (the Form; the `section→span`
  work is [[0184-rename-atomic-section-to-span]]).

## Verification

`compileall` clean; grammar / device-schedule / realizer / ritornello / analysis-figure
suites pass. Compose of `prelude`, `fortspinnung`, `gavotte` is **byte-identical** on
`.note` / `.mid` / `.trace` / `.ly` vs the `74c4d55` baseline — the rename is
output-neutral (the `V.→F.` opcode change is internal routing + diagnostic trace leaves
only). Relates to [[0180-definitions-conflicts-vocabulary-hierarchy-forces]] and the §A
renames (0181–0183), the `section→span` rename (0184). `treatment → transform` remains
deferred to the engine-unification (A002).

Note: this branch also carries an independent bug fix,
[[0186-gestureseed-missing-minor-affinity-field]] (a behaviour-activating fix, not
output-neutral), and files [[0187-spun-applied-dominant-register-leap]].
