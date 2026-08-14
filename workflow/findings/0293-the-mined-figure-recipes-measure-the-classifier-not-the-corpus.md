---
id: 0293
slug: the-mined-figure-recipes-measure-the-classifier-not-the-corpus
severity: high
disposition: implemented
scope: src/analysis/device/figure_shapes.py, src/analysis/device/figure_shapes_osc.py, src/analysis/device/figure_mine.py, src/analysis/device/figure_gates.py
rules: [E007, D010, L021]
blocked_by: []
---

# The mined figure recipes measure the classifier, not the corpus

Three independent measurements, taken while verifying the `preludes` and `inventions` mines
(2026-08-07), say the same thing: the quantities in `figure_recipes.yaml` are dominated by
artefacts of `figure_shapes.classify` rather than by the music. The mine is reproducible and
its inputs are current — this is not staleness. It is that the numbers do not mean what the
schema says they mean.

## Evidence 1 — 28-31% of `F.arpeggio` "runs" are fragments below `RUN_MIN`

`figure_shapes._run_claim` builds a group from `resid`, the list of **figuration-band unclaimed
indices**, which is *not* contiguous in `toks`. `_commit` requires `len(group) >= RUN_MIN` (3).
But `classify`'s output loop regroups by **token contiguity**:

```python
while j < n and (claimed[j] or "unclaimed") == figure:
    j += 1
out[figure].append(list(toks[i:j]))
```

So a legitimate 3-note arpeggio claimed at indices 0, 2, 5 is emitted as three runs of length 1.
`figure_measure.band` then measures the fragments. Measured over both slices:

| slice | figure | runs | `len < RUN_MIN` | length histogram (<=8) |
|---|---|---:|---:|---|
| preludes | F.arpeggio | 2850 | 813 (28%) | 1:494, 2:319, 3:1308, 4:402, 5:133, 6:83, 7:39, 8:7 |
| preludes | F.scale | 4490 | 783 (17%) | 1:486, 2:297, 3:1817, 4:714, 5:379, 6:338, 7:220, 8:90 |
| inventions | F.arpeggio | 269 | 86 (31%) | 1:48, 2:38, 3:118, 4:29, 5:20, 6:7, 7:7, 8:2 |
| inventions | F.scale | 470 | 48 (10%) | 1:31, 2:17, 3:140, 4:103, 5:78, 6:59, 7:23, 8:9 |

494 single-note "arpeggio runs" in the preludes. A one-note arpeggio is not a thing.

This reaches the notes. `notes_per_run` ships as `[2, 4]` (preludes) / `[2, 3]` (inventions) —
a `p25` of **2**, below `RUN_MIN`. `realize_resolve`'s `resolve_run_len` sweeps that inclusive
range, so the VM will lay 2-note broken chords, which `realize_contract.assert_run_realizes`
must then reject on its own `RUN_MIN` branch. The mine and the construction contract are stated
over the same constant and disagree about it.

It also biases `contour`: `figure_measure.contours` skips `len < 2` but forces every 2-note
fragment to `up`/`down`, never `arch`, so 319 + 38 fragments are counted as directional evidence.

## Evidence 2 — 26% of the preludes' `F.trill` is repeated notes with a 0-semitone reach

`figure_shapes_osc.osc_mask` fires on `toks[i].midi == toks[i+2].midi`, which a repeated note
satisfies trivially. `osc_subtype` then routes a run with **no partner at all** to `F.trill`:

```python
partners = [t.midi for t in run if t.midi != axis]
if not partners:
    return "F.trill"
```

and `axis_interval` returns `0` for it. The shipped preludes recipe is
`axis_interval: {2: 47, 1: 27, 0: 26}` — better than a quarter of the mass is a repeated note
called a trill. `inventions` carries no `0` bin (`{2: 52, 1: 48}`), which is consistent with
repeated-note textures being a prelude idiom, not with the bin being real ornamentation.

`realizer.realize_dist.Dist` accepts `0` (an int key, weight in 1..100), so the overlay loads and
the narrow-oscillate realizer is handed a 0-semitone neighbour reach — an ornament that is a
repeated note.

## Evidence 3 — the `self_keep` gate is vacuous on a DETECTED discovery

`figure_gates.self_keep` asks what fraction of a figure's labelled cells the partition claims for
it. That is a real measurement when the labels are independent. But `detect_figures.detect_figures`
*is* `figure_shapes.classify` over every voice-bar, and `detected_raw.json` is its output. The
miner then re-runs `classify` on the same cells. Agreement is therefore analytic, and the numbers
are exactly what that predicts:

```
preludes    F.arpeggio recall=1.0  F.scale recall=1.0  ... all eight figures recall=1.0, passes=True
inventions  identical
coverage 100%  (16104 covered / 0 residue cells)  |  (1492 covered / 0 residue cells)
```

Coverage is 100% with **zero** residue for the same reason: every label came out of `CORE`, so
nothing can be residue. A gate that cannot fail is not a gate (E007), and reporting `passes: true`
against it states evidence that was not gathered.

The note-level `confusion` table is the one honest number in the evidence file, and it is much
less flattering: `F.arpeggio`'s own share of the notes in its own cells is **41%**, with 26%
unclaimed; `F.suspension`'s is **15%**.

## Evidence 4 — the shape fields do not distinguish two different repertoires

The prompt's own cheapest falsification (`figure_recipes_mine.md` step 4). Preludes (96 movements)
vs inventions (15):

| field | preludes | inventions | verdict |
|---|---|---|---|
| `F.scale direction` | `{down: 55, up: 45}` | `{down: 55, up: 45}` | **identical** |
| `F.scale notes_per_run` | `[3, 5]` | `[3, 5]` | identical |
| `F.osc_axis notes_per_run` | `[3, 6]` | `[3, 6]` | identical |
| `V.neighbour notes_per_run` | `[3, 3]` | `[3, 3]` | identical |
| `V.turn notes_per_run` | `[5, 5]` | `[5, 5]` | identical |
| `F.arpeggio contour` | `{arch: 50, up: 27, down: 23}` | `{arch: 48, up: 28, down: 24}` | within 2 |
| `F.osc_axis axis_interval` | `{3: 43, 4: 23, 5: 21, 7: 13}` | `{3: 42, 4: 26, 5: 22, 7: 10}` | within 3 |
| `V.neighbour axis_interval` | `{2: 55, 1: 45}` | `{2: 56, 1: 44}` | within 1 |
| `F.arpeggio currency` | `{16: 47, 8: 41, 32: 12}` | `{8: 67, 16: 33}` | **differs** |
| `F.scale currency` | `{16: 66, 8: 23, 32: 11}` | `{16: 84, 8: 16}` | **differs** |

Every field except `currency` comes back the same across two repertoires measured 10x apart in
size. That is the predicted signature of measuring the segmenter: `notes_per_run` is a percentile
of run lengths the classifier itself gated at `RUN_MIN`; `direction` is up-vs-down over monotonic
runs, ~50/50 in any tonal music; `axis_interval` is bounded by `LEAP_SEMITONES` and dominated by
the third in any triadic music; `V.turn`/`V.neighbour` lengths are pinned by `_TURN_MAX` /
`_NEIGHBOUR_MAX`.

`currency` is the one field genuinely free of the shape predicate (`classify` only gates
`denom >= 8` via `in_figuration`), and it is the one field that separates the slices. That is
consistent, and it is the finding's one positive result.

## Repro

```bash
python tools/analysis/mine_figure_recipes.py --discovery data/mined/preludes/detected_raw.json --decorated data/mined/preludes/decorated --name preludes
```

Reproduces the committed artefact byte-identically. Read `figure_recipes.evidence.json`: every
`self_keep_recall` is `1.0`, coverage is 100%, residue is 0. Then read
`figure_shapes.classify`'s output loop against `_run_claim`'s use of `resid`.

## Resolution shape

Four things, and the order matters because each invalidates the numbers below it.

1. **Group runs once.** `_run_claim` and `classify`'s emit loop must agree on what a run is. The
   likely canonical form: `classify` returns the claimed groups it built, rather than re-deriving
   groups by token contiguity. Fixing at source (not filtering fragments in `figure_measure`) —
   a function that drops short runs would be the illegal "fixes things" kind.
2. **A run with no partner is not a trill.** Decide what a repeated-note run is (it is plausibly
   `F.hold` at figuration speed, or genuinely unclaimed) and route it there. `axis_interval` must
   not be able to return 0 into a shipped distribution.
3. **Make the gate falsifiable, or delete it.** `self_keep` against a detected discovery is
   circular by construction; either the gate runs against an independently-labelled discovery, or
   `passes` must stop being emitted for detected inputs rather than reporting a tautology as
   evidence. The note-level `confusion` table already does honest work and should be the gate.
4. **Re-mine and re-promote both slices, then audition.** The live shared overlay
   (`data/grammars/device_schedule/figure_recipes.yaml`) and `inventions.yaml`'s `figures:` span
   both carry these numbers today.

## Related

- **#0268** — the mine carries no distinctiveness measure. Evidence 4 is what that absence looks
  like from the other side: not just "frequency is not characteristicness", but that the shape
  fields carry no slice signal at all to be characteristic *with*.
- **#0292** — the unmined-genre fallback. Orthogonal: that is about serving the wrong slice's
  numbers, this is about the numbers being wrong for every slice.
- **#0291** — `wontfix`, archived under the "build vm and excise figuration" ruling. This finding is
  **not** ladder-shaped and does not reopen it: nothing here proposes touching `realize_ladder.py`
  or `FIGURATION_CHORD_TONE_LADDER`. The overlap is only that both concern whether the figure's
  shape is mined or authored.
- The mining prompt that surfaced this (steps 2-4) was written and then **binned unbuilt** by the
  operator on 2026-08-07, on two grounds: its ladder sibling-task was overtaken by the VM ruling,
  and its founding claim — a stale pre-rebuild overlay — was wrong. That claim is separately
  disproved above: both slices were mined against `canonical.db` and promoted at `e98845fa`, and
  the miner reproduces both artefacts byte-identically from the committed inputs. **The mine still
  has a job; this finding is what that job is.**

## Resolution

The mine's CODE was corrected under the operator's "reduce to honest signal" decision. Left
`open`: the code is complete, but the finding is not fully resolved until the operator re-mines +
re-promotes both slices AND the shared-overlay CONSUMERS (`realizer` / `composition_model`, another
agent's domain) are adapted to the reduced overlay shape — neither is done, and neither is mine to
do. What landed:

1. **Run-grouping fixed at source (Evidence 1).** `figure_shapes.classify` no longer re-derives
   runs by token contiguity. Each claim pass now RECORDS the group it built and `classify` returns
   exactly those; the figuration passes emit their RUN_MIN-gated non-contiguous residue groups
   intact. A 3-note arpeggio claimed at token indices 0,2,5 is one run of 3, not three of 1. Not a
   downstream filter (that would be the illegal "fixes things" kind) — the segmenter itself is
   corrected. Fixture: `tests/analysis/figure_shapes_test.py::check_noncontiguous_arpeggio_is_one_run`
   (rejects the old emit-by-contiguity behaviour).

2. **Vacuous gate removed (Evidence 3).** `figure_gates.self_keep` and `MIN_SELF_KEEP` are deleted;
   `figure_mine` no longer emits `self_keep_recall`/`self_keep_cells`/`passes`. Scoring `classify`
   against a `classify`-derived discovery is analytic (recall 1.0, coverage 100%, zero residue by
   construction — an E007 gate that cannot fail). The note-level `confusion` table is kept as the
   one honest, reported gate.

3. **Reduced to honest signal (Evidence 2 + 4).** `figure_recipes.build` now emits `currency` as
   the sole mined distribution (only for the figuration figures whose classifier gates only
   `denom >= 8`: arpeggio/scale/osc_axis — currency is the one field that separates the slices).
   The shape fields (`contour`, `direction`, `axis_interval`, `notes_per_run`, the turn/neighbour
   lengths) are relabelled `evidence.classifier_diagnostics` — reported for diagnosis, never a
   distribution the realizer picks from — because they are pinned by classify's own constants and
   carry no slice signal. Because `axis_interval` is now diagnostic-only, the repeated-note
   0-semitone "trill" (Evidence 2) no longer reaches a shipped recipe; an added assert in
   `figure_shapes_osc.osc_subtype` makes a 0-reach axis-figure claim throw rather than ship (a
   tripwire against a future regression that weakens the LEAP/partner guard).

Docs updated in the same change: `src/analysis/docs/figure_recipe_mining.md` (§2 mined-vs-diagnostic
split, §3 gate removal, §6 deliverable, §8 ledger) and `src/analysis/docs/detect_pass.md` (the
discovery==classify circularity). No `grammar_yaml_schema.md` exists under `src/analysis/docs`
(the schema lives in `docs/Tier3_Design/`, out of this session's domain — its figure-recipe field
meanings still need the same currency-only correction).

**Pending (NOT done here):** (a) operator-approved re-mine + re-promote of `preludes` and
`inventions` (regenerates `data/grammars/device_schedule/figure_recipes.yaml` + `inventions.yaml`
`figures:` span with the reduced shape) then audition; (b) adapting the overlay consumers
(`device_schedule_vm_route._mined_recipes`, `realize_recipe_load`, and the `Recipe`/`Dist` model)
to a currency-only overlay, plus `tests/device_schedule_figure_overlay_test.py` which today asserts
the old top-level `contour`/`direction`/`axis_interval` fields. The committed yaml overlays are
UNCHANGED by this session, so those consumers stay green until the re-mine lands.

## 2026-08-14 re-mine + consumer adaptation

Both pending items done; audition clean; `disposition: implemented`.

**Re-mine.** `tools/analysis/analyse.py` is NOT the re-mine tool: it runs DETECT over the raw slice
with no barrable filter and dies on the first unbarred movement (`preludes` carries movement 368,
metre-less). The full engine (`tools/analysis/analysis_engine.py`) is correct -- phase 2 drops the
unbarred, phase 9 writes the decorated `.txt` set, phase 11 mines the recipe. Run from the worktree
so the #0293 code is used, BLAS-capped:

```
analysis_engine.py --name preludes   --genre prelude --max-actuators 4 --db <main>/corpus/canonical.db
analysis_engine.py --name inventions --genre invention                --db <main>/corpus/canonical.db
```

-> `data/mined/{preludes,inventions}/figure_recipes.yaml` (+ `.evidence.json`), both ENGINE GREEN,
coverage 100%. The other phases are deterministic re-derivations from unchanged code, so the churn
outside the figure files is the re-run's timings (`run.json`) and the classify-affected
`detected_raw.json`; the live `data/grammars/` are untouched by the engine (phase 10 writes only
into `data/mined/<slice>/grammars/`).

**New overlay structure (currency-only).** Each figure now carries `realize`, `n`, `currency` (only
the three figuration figures classify gates on `denom>=8`: arpeggio/scale/osc_axis), and
`evidence: {chordtone_pct, classifier_diagnostics, currency_censored?}`. No top-level
`contour`/`direction`/`axis_interval`/`notes_per_run`; no `self_keep`/`passes`. The
run-grouping fix shows in the DIAGNOSTICS (preludes `F.arpeggio` runs 2850->2310, `notes_per_run`
diagnostic `[2,4]->[3,4]` -- the sub-`RUN_MIN` p25 is gone; contour arch 50->63). `currency` is
UNCHANGED by the fix (a run's `rhy_denom` survives fragment-merging), which is the finding's positive
result standing up. The promoted `F.arpeggio` block, preludes:
`{realize: broken_chord, n: {cells: 1985, pieces: 93, runs: 2310, notes: 8994, maj: 45, min: 48}, currency: {16: 47, 8: 41, 32: 12}, evidence: {chordtone_pct: 100}}`.

**Consumer adaptation (fix at source, NOT re-adding shape to the overlay).** The shape fields
genuinely reach two resolvers (`resolve_run_len` reads `notes_per_run`; `resolve_axis` asserts
`axis_interval`), so they are the "consumer genuinely needs a shape field" case. Resolved by the
sanctioned route -- authored/base default, never invented, never re-shipped in the overlay:

- `data/grammars/device_schedule/base_recipes.yaml`: the figure `figures:` entries gain AUTHORED
  shape -- `notes_per_run` + `contour` (arpeggio) / `direction` (scale) / `axis_interval` (trill).
  Justified by Evidence 4: measured 10x apart in size two slices return the same shape, so it is a
  characteristic of the realise primitive, not a slice measurement. Values track the run-grouping-
  corrected diagnostics; `F.trill.axis_interval` is `{2: 52, 1: 48}` -- the 0-semitone repeated-note
  bin (Evidence 2) is excluded. `grammar_recipes.parse_figure` reads only `realize` and ignores the
  extra keys, so the device-schedule parser is unaffected; only `realize_recipe_load` reads them.
- `src/realizer/realize_recipe_load.py` (`_build`, `_shape`, `load_recipes`): SHAPE + `realize` now
  come from base, `currency`/`currency_censored`/`evidence` from the per-slice mine. The
  `MinedFigureRecipe` model is UNCHANGED (it still carries every field; only the source moved), so
  the resolvers (`realize_resolve`, `realize_osc_axis`) need no edit -- they read recipe fields
  agnostic to origin. `realize_recipe.py` docstring updated (doc drift).
- `src/realizer/realize_resolve.py` (`resolve_run_len`): added a defensive assert that a note-maker
  never reaches it with `notes_per_run == (0,0)` -- converts a silent empty run into a loud
  "author a `notes_per_run` in base_recipes" throw (state_subject/suspend delegate and never reach).
- `data/grammars/device_schedule/figure_recipes.yaml` (shared/preludes) + `inventions.yaml`
  `figures:` span promoted currency-only; the `meta: {slice, genre}` attribution stamp (#0292 gate)
  preserved.
- `tests/device_schedule_figure_overlay_test.py` + `tests/realizer_recipe_load_test.py` updated to
  the base-shape/mine-currency split; a new `check_promoted_overlays_ship_currency_only` guards the
  #0293 invariant (an overlay re-shipping a top-level shape key fails loud). 27 passed.

**Compose before/after (prelude+invention x {C,G,D} x {1000,2000}, `--mechanical --no-pdf`).** All 12
composes GREEN both sides. Per-piece bar/note/error counts IDENTICAL; fault classes IDENTICAL
(`chord_not_stated` 109, `unrooted_arrival` 12 -- both pre-existing, the VM instrument and the
harmonic-plan fault, neither introduced here); zero warnings; NO new fault class. The `.note` files
are BYTE-IDENTICAL before/after. Root cause of byte-identity, verified in the realizer: the
device-schedule surface is spun-dominated (`spun_dialogue`/`parallel`/`gesture` via `state_subject`,
which delegates rhythm and touches no shape field); the lone per-run realizer reached is
`broken_chord` on the ~1 pedal span, and it sweeps a BAR-CONTINUOUS climb indexed by
`notes_before + k`, so `notes_per_run` only SEGMENTS a continuous pitch sequence and is inert on the
total bar; `contour` arch/up both resolve to ascending; `F.trill` at D.close is rendered by the
CADENCE engine, not `realize_osc_axis`, so its `axis_interval` never reached the surface. The removed
fields were carrying no signal to the engine -- exactly the finding's thesis -- so the honest-signal
reduction is byte-neutral on the composed music while the currency (the real signal) is preserved.

**Bob (isolated, `prelude_C_2000`).** Competent, purposeful figuration: a perpetual-motion semiquaver
bariolage treble over a stepwise-descending quarter-note bass, a fortspinnung ascent, and a clean
note-value-decelerated 6-5-4-3-2-1 close to the tonic. No inertness, chatter, or audible parallels in
the sampled span. Not a masterpiece (square harmonic rhythm) but idiomatic and cadentially coherent.
Byte-identical to the previously-approved surface -> undegraded.

**Latent (documented, not a regression):** `F.osc_axis`/`V.turn`/`V.neighbour` remain mine-only
figures (no device expands them, so no resolver reaches them). A future bariolage genre scheduling
`osc_axis` would need its shape authored in `base_recipes.yaml`; until then `resolve_run_len`'s new
assert makes the absence loud rather than a silent empty run.
