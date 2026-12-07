# The device-schedule executor — full VM realisation + the trace tree

Operator 2026-07-15. Design freeze (E001/E002) for **fleshing out the device-schedule
executor completely** and **reworking `.trace` into a single indented tree**. This is the
sibling of, and downstream from, `grammar_yaml_schema.md` (the analyser⇄executor *contract*):
that document fixes what the grammar carries; **this document fixes how the executor turns it
into notes, and how the run explains itself.**

Scope was set by the operator (2026-07-15): **full VM wiring** — the grammar gains
`figures`/`devices`/`rules` as data; the executor expands each device through a data-driven figure
layer and a scoped rule layer; the cell **develops** in the spin devices; `D.sequence.up`
genuinely **ascends**; the close keeps its harmonic **bite** (4-3 suspension + cadential trill).
The `.trace` becomes one **box-drawing tree** with a legend, read top-to-bottom == bar-to-bar.

`D.imitate` (real two-voice imitation) is **out of scope for this type** — the fortspinnung
grammar's transition matrix never emits it (see §11 deferred).

---

## 0. Verdict — what makes the POC "elementary", and the fix

`prelude_fortspinnung_C_1000` is elementary because the executor is **half a VM**. It walks the
`schedule` (the device Markov chain) into a device plan, but the per-device realisation is
**hardcoded Python** (`device_schedule_model._realize`): every device collapses to one of two
figure families, the `figures`/`devices`/`rules` layers of the schema **do not exist in the grammar
YAML**, and **none of the three layers reach the trace**. The `.trace` is a flat, interleaved
`L1/L2h/L2s/L3` dump in pipeline-emission order — it cannot tell you what the engine did at bar N.

The fix is one change with two faces: **make the executor a real three-ISA VM driven by data**,
so that the trace tree at §8 has genuine content to show at each level. The two asks are the same
work — the tree can only show `device → figures → rules → realisation` if the executor actually
expands the plan through those layers (A002 one engine, A003 rules-are-data, A008 pure core).

**Hard invariant preserved:** the round-trip acceptance gate (`analysis/device/device_recover.py` —
recover the device chain from the notes alone) stays green. Every device keeps its recoverable
signature (§7). Enriching a device's figures never touches the bass/harmony feature the recovery
reads.

---

## 1. Architecture — the VM and its seams

The executor is a VM with three fixed instruction sets (the **ISA**, authored code) bound to
**mined/authored parameters** (the grammar, data). One executor; the mined SLICE is selected
purely by which `schedule` grammar is loaded (it selected one of five prelude TYPES until
2026-08-03; those were the deleted classifier's buckets). The shared **vocabulary** (figures,
device policies, rules) lives in ONE base recipes file — the shared-vocabulary conviction of the
grammar-engine design — while the SCHEDULE (the form) is per slice, as is each device's
`span_bars`, which the slice measures for itself and which overrides the base file per device.

```
                     data (grammar)                         code (ISA, authored once)
  ┌─────────────────────────────────────────┐   ┌────────────────────────────────────────┐
  │ <slice>.yaml: schedule + members + spans │   │ walk         : schedule -> device plan  │
  │ base_recipes.yaml : figures/devices/rules  │   │ figure ISA     : figure -> figure binding   │
  └─────────────────────────────────────────┘   │ device ISA   : device -> realise policy │
                                                 │ rule ISA     : scoped checkers + levers │
                                                 │ trace tree   : plan -> indented tree     │
                                                 └────────────────────────────────────────┘
```

### 1.1 The loop (maps 1:1 onto the existing `CompositionModel` seams)

| Pipeline seam (driver.compose) | VM stage | RNG? |
|---|---|---|
| `body_bars` | walk the schedule → device chain → **body length = Σ per-device span over the BODY devices** (§1.2); the final cadence is APPENDED past it | A005 (planner) |
| `plan_spine` | tile devices into bar blocks; derive the key journey (a fifth per `D.modulate`) | A005 |
| `build_spans` | **expand** each block: device ISA → figure schedule → `FigurationSpec`s; select rules-in-scope; **build the trace tree**; plan the harmonic grid | A005 |
| `render_body` | realise each `FigurationSpec` (pure); report per-section note counts to the tracer | none (pure) |
| `_gate_and_score` | the piece checker enforces the global rules; scores | none |
| `tracer.write` | serialise the trace tree (+ faults/scores footer) | none |

All draws (figure selection where a device draws, cadence tells) happen in the planner and are
frozen into the `FigurationSpec`/`CadenceSpec`; `render_body` is a pure function of the frozen
plan (A005/A008). The trace tree is built in `build_spans` from data known there; the render
note-counts are merged at serialise time (§8.4).

### 1.2 Length model — R is the sole length knob

Piece length is decided by ONE knob, **R ∈ [0, 1)** (repeatability), and nothing else. R lives on
the schedule (`schedule.R`, per-type mined default 0.90; overridable via `brief.schedule_r`). It is
the **continue-vs-close** probability inside the walk: after *k* appended stations the running
chance of continuing to develop is **R^k** (`m *= r` each step), otherwise the walk heads to
`D.close`. So the cumulative reach is `P(K ≥ n) = R^{n(n-1)/2}` — self-limiting, no runaway:

- **R → 0** → ~1 station → **short** piece; **R → 0.99** → many stations → **long** piece.
- At R = 0.9 the station count K is typically 3–5 (matches the shipped chains).

R sets the number of **stations** (K); total **bars** = the sum of each station's characteristic
span. That span is **data** — each device's `span_bars` in `base_recipes.yaml` (§2), NOT a
hardcoded table — and it is a *fixed characteristic length per device*, so it never competes with
R as a length source: cross-seed length variety comes entirely from R varying K. (A mined
`span_bars` *band* drawn per seed is a later refinement, §11; this pass keeps a single value so R
stays the unambiguous knob.)

```python
# body_bars — transparently R-driven; the close is APPENDED past the body (unified_close.md Stage 3).
def body_bars(self, *, brief) -> int:
    body = self._body_devices(brief)                  # the R-driven walk, EXCLUDING the terminal D.close
    total = sum(self._recipes.span_bars(dev) for dev in body)    # data: device.span_bars
    return max(MIN_BODY_BARS, total)                  # floor only guards the degenerate R->0 piece
```

STAGE-3 UPDATE (unified_close.md): the length method is `body_bars` (its historical name in this
doc, `resolve_total_bars`, predates the length-as-output rename). It sums `span_bars` over the
BODY devices only -- the terminal `D.close` is NOT counted, because the final cadence is APPENDED
past the body by the shared close engine (`close.close_append`), not carved out of the walked
total. `MIN_BODY_BARS` (the shared body floor) is the only surviving constant and bites only when
R → 0 yields a single station too short to cadence.

**Prelude arc gather (#0207).** On the prelude family only, `plan_devices` (`device_schedule_geometry.py`) post-processes the
walked chain: with a per-seed **~14%** draw it replaces the pre-cadence device with a `D.pedal` (the
held-dominant gather), and `tiled_blocks` widens it to three bars (`device_schedule_gather`). Both
run inside the SHARED derivation, so every seam re-derives the same chain. `build_spans` then
overrides the gather bars' grid slots so the arpeggio summit traces **4 → #4 → 5** into a cadential
i(6/4) apex (`device_schedule_gather_harmony`), the #4 a declared `raised_natural_pcs` alteration;
`FigurationSpec.summit_headroom` marks the gather's chromatic reserve. Each chord window applies it
only if that window can raise the instrument's highest key, so the plain tonic summit can use that key. The gather substitution is a no-op off the prelude family or on unselected seeds, so the original device chain is
unchanged. See finding 0207.

Pedal arpeggios check the first sounded rung against the instrument's lower compass. The ladder
can omit the root on a seventh chord, so its unsounded base may lie below the lowest playable note.
An ordinary pedal arch can rotate its complete ladder by chord member when its root-aligned seat
is unavailable. The rotation keeps the rhythm and every rung, and the final bar lands on the
lowest third in the selected ladder. A chromatic gather plans a common octave for its specified
summit sequence across the entire gesture. When the full ladders do not fit that octave, it takes
the widest playable ladders with the same chord members at the summits and a final landing on
the third.

---

## 2. The data — `base_recipes.yaml` (shared vocabulary, A003)

New file `data/grammars/device_schedule/base_recipes.yaml`, loaded **once** by the executor
(not per slice). Per-slice files (`preludes.yaml`, `inventions.yaml`) keep `schedule` + `members`
— plus, since 2026-08-03, that slice's own mined `span_bars`, the ONE part of the vocabulary a
slice states for itself: the eight base spans are authored and shared, and re-sizing them from
one slice's measurement would repeat the classifier's collision in a different column. The rest
of the vocabulary is shared across slices (one closed figure/device/rule set). Per-slice
`expands`/`figure_order` **overrides** are a future extension (§11, when the miner emits them).

```yaml
# base_recipes.yaml — the shared device-schedule ISA bindings (authored-as-data).
# All weights integers 0..100 (grammar_yaml_schema.md notation). A figure binds to ONE primitive;
# a device binds to ONE policy + its harmony op; a rule binds to ONE checker + a scope.
figures:
  F.subject:    {realize: state_subject}                       # the drawn invariant cell
  F.arpeggio:   {realize: broken_chord, currency: {16: 70, 8: 30}}
  F.scale:      {realize: scale,        currency: {16: 70, 8: 20, 32: 10}}
  F.hold:       {realize: hold,         currency: {2: 60, 1: 40}}
  F.suspension: {realize: suspend, prep: held, resolve: down_step, on: strong_beat}
  F.trill:      {realize: oscillate,    pitches: two_adjacent, currency: {32: 100}}
devices:                                                  # span_bars = the device's characteristic
                                                          # length (data); R (not this) is the length knob.
  D.sequence.down: {policy: spin, harmony: {op: sequence, dir: down}, develop: descend, span_bars: 6, expands: {F.subject: 100}}
  D.sequence.up:   {policy: spin, harmony: {op: sequence, dir: up},   develop: ascend,  span_bars: 6, expands: {F.subject: 100}}
  D.trade:         {policy: spin, harmony: {op: sequence, dir: down}, develop: state, swap_period_bars: 2, swap_halves_at: 0.65, span_bars: 4, expands: {F.subject: 100}}
  D.modulate:      {policy: spin, harmony: {op: modulate, step: fifth}, develop: descend, span_bars: 4, expands: {F.subject: 100}}
  D.solo:          {policy: spin, harmony: {op: solo},     develop: state, span_bars: 6, expands: {F.subject: 100}}
  D.pedal:         {policy: pedal, harmony: {op: pedal, degree: 5}, span_bars: 3, expands: {F.arpeggio: 60, F.scale: 40}, bass_figure: F.hold}
  D.close:         {policy: cadence, harmony: {op: cadence, strength: 5, locus: home}, span_bars: 2, expands: {F.suspension: 55, F.trill: 45}}
rules:
  R.metricConsonance: {enforce: metric_consonance, scope: global}
  R.roleBraid:        {enforce: role_braid,        scope: global}
  R.noParallels:      {enforce: no_parallels,      scope: global}
  R.picardy:          {enforce: raise_final_third, scope: {phase: close}}
```

Loaded + validated by a new sibling `grammar_recipes.py` (as built,
`src/device_schedule/device_schedule_grammar_recipes.py`; defensive, house idiom: unknown figure
primitive, unknown device policy, unknown rule checker, or a bad scope → fail loud, §9).

---

## 3. Figure ISA — a figure becomes a figure (authored binding)

The **primitive → realisation** binding is code (the fixed engine); the figure → primitive map is
data (`figures`). The note-making is the **existing figuration engine** — a figure binds to a figure
family, it does NOT introduce a new note maker (A007 reuse). Table (`figure_isa.py`; as built,
`src/device_schedule/device_schedule_figure_isa.py`):

| primitive (`realize:`) | binds to | notes made |
|---|---|---|
| `state_subject` | `spun_gesture` family, carrying the drawn `GestureCell` | the invariant cell, tiled/spun |
| `broken_chord`  | `arpeggio` family | chord-tone arpeggiation |
| `scale`         | `scalar` family | stepwise run |
| `hold`          | the pedal support voice (held degree) | a sustained pedal tone |
| `suspend`       | cadence tell `suspension-4-3` | a prepared 4-3 suspension at the close |
| `oscillate`     | cadence tell `cadential-trill` (at a close) / `bariolage` (in a body span) | a written-out trill/neighbour |

A figure with no primitive binding is a config error (fail loud). A discovered pattern needing a
new primitive is a logged `TODO(primitive)` (schema §4) — never silently dropped.

---

## 4. Device ISA — a device realises its span (policy + harmony op)

Each device binds to ONE **policy** (authored, `device_isa.py`; as built,
`src/device_schedule/device_schedule_device_isa.py`) that decides *how its figures tile
its span*. `_realize` (currently a hardcoded if-ladder over device names) is replaced by a
**policy table** (A001: declarative dispatch, no if-chain). Four policies cover the fortspinnung
vocabulary:

| policy | devices | material | harmony op | distinguisher |
|---|---|---|---|---|
| `spin`  | `sequence.down/up`, `trade`, `modulate`, `solo` | the **invariant cell** (`F.subject`) spun per chord | descending-fifths progression (or key step / solo) | `develop` mode + `lead_part` (the owner schedule's part) + key op (below) |
| `pedal` | `pedal` | `F.hold` in the bass + a drawn upper figure (`F.arpeggio`/`F.scale`) over a **moving** progression | held pedal `degree` (5 = dominant gather) | bass holds one pc |
| `cadence` | `close` | the cadence **tells** are the figures (`F.suspension`, `F.trill`) | authentic cadence, `locus: home` | the final PAC |

The **spin** policy is the identity policy: the cell is the material (honouring the mined-grammar
conviction — the invariant cell threads the piece), and the devices differ by *what the spin
does*, not by swapping the figure:

- `sequence.down` → `develop: descend` (a **rosalia**: the cell restates a diatonic step lower per
  statement — it travels instead of rotating in place; renderer already supports `spun_develop="descend"`).
- `sequence.up` → `develop: ascend` (the mirror rosalia — **new** renderer mode `spin_bar_ascend`,
  and `FigurationSpec.spun_develop` gains `"ascend"`). This is the fix for "seq.up folds onto seq.down".
- `trade` → `develop: state`, `lead_part` alternates between the two outer parts (soprano/bass) every
  `swap_period_bars` — the owner schedule's turns (`planner.device_schedule_owner`), which the ISA
  stamps per span as a part index (nvoice_parts.md K3) — and that period HALVES once at `swap_halves_at` of the piece (the carrier-swap and its one
  structural escalation; data-driven). The period is the corpus MEDIAN across the fifteen
  inventions (half-bar x3, one bar x1, two bars x6, four bars x3) and the halving is the dossier's
  "standard, and often the only, structural escalation", placed at the form dossier's climax PRESS
  (55-75% of the span). Without it a mined 33-bar ground device is seventeen identical exchanges.
- `modulate` → the key journey steps a fifth here (the harmony op), `develop: descend`.
- `solo` → the FIGURE sounds alone in its bars: the texture plan seats the non-runner T and the render renders the runner alone, never the pair then a drop (`realizer.realize_spun_delegate`, prelude_voices.md S10 S1.4 B1). Which voice that is follows the span's `lead_part`, drawn per piece (`device_schedule_solo.solo_lead_part`, #0359): the formation's first part (the soprano) in ~4 pieces of 5, its foundation (the bass) in the rest.

`expands` is genuinely **consulted** where a policy draws (the `pedal` upper figure, the `close`
tells); for `spin` it is descriptive corpus data — the figure IS the cell, not a drawn figure
(honesty ledger §10). The `figure_order` (when a device carries one) orders the drawn figures; a
single-figure device needs none.

### 4.1 Figure schedule (planner, A005)

`figure_schedule.py` (as built, `src/device_schedule/device_schedule_figure_schedule.py`) turns a device block + its recipe + the seeded RNG into the frozen per-bar/
per-sub-span **figure assignment** (which figure realises which bars; which part leads them is the
owner schedule's, stamped as each span's `lead_part`). For a
`spin` device the schedule is `[F.subject]×bars`; for `pedal`, `F.hold` (bass) + a drawn upper
figure per bar; for `close`, the drawn tell set. Deterministic; the assignment is carried into the
trace tree and reflected honestly (the trace never labels a bar with a figure the renderer did not
realise — D003).

---

## 5. Rule ISA — scoped constraints (declared, surfaced, enforced)

A rule binds a **checker** to a **scope** (`grammar_yaml_schema.md` §rule-binding): `global`
(every note), `{phase: X}`, or `{device: X}`. The executor's rule layer does three things,
honestly separated (§10):

1. **Declare** the rules-in-scope for each device/phase (data) — this drives the `rules` line
   under each device in the trace tree.
2. **Enforce (global):** the existing `piece_checker` already enforces the global-scope rules
   (metric consonance, parallels, role braid) post-realisation (D010/D012: guards detect,
   generation continues). The executor does NOT reimplement them (A007).
3. **Enforce (realisation levers):** the two rules that genuinely act during realisation are
   wired at the point they bite — `R.roleBraid` (the support-voice hold cap, already in the spun
   support) and `R.picardy` (`{phase: close}` — raise the final third in a **minor** close; carried
   to the cadence spec). These appear in the trace with their scope, and `R.picardy` is shown
   **inactive** in a major piece (the scope predicate is false), so the trace tells the truth
   about what fired.

Rule scope is a **table**, not an if-chain (A001). As built it has no module of its own: the
loader parses each rule's scope (`device_schedule_grammar_recipes.py`) and the rule ISA selects the
rules in scope (`src/device_schedule/device_schedule_device_rules.py`).

---

## 6. Determinism (A005) & layering (A006/A009)

- Every draw (figure selection, cadence tells, the walk) is in the planner; `render_body` and the
  trace serialiser are pure. Same `(grammar, seed, key, R, λ)` → identical `.note` bytes.
- The trace tree is a **pure by-product** of the frozen plan; it never reaches the engraved
  `.note` (S001). The tracer is a process-edge sink (A008); the tree node type + serialiser are
  generic (`tracer_tree.py`) and know nothing about music — the device model builds the tree and
  hands it to the tracer's generic `trace_tree` port (A006 keeps the sink domain-agnostic).

---

## 7. Round-trip preservation — the signatures that must survive

`analysis/device/device_recover.py` detects each section's device from the notes alone. The VM rework
must preserve each signature; §4's enrichments touch only the material the recovery ignores:

| device | signature the recovery reads | preserved because |
|---|---|---|
| `solo` | one voice absent | the render renders only the figure's voice in solo bars, the other seated T (#0359; S1.4 B1) |
| `pedal` | bass holds one pitch-class | `F.hold` holds `degree` across the span (moving harmony above) |
| `trade` | the running (dense) voice migrates between voices | `lead_part` still alternates (the owner schedule's turns); the swap is the carrier |
| `modulate` | the section's implied key differs from the previous | the key journey still steps a fifth here |
| `sequence.down/up` | the bass roots move by a fixed interior interval (the fifths) | `develop=descend/ascend` changes the UPPER cell, not the bass fifths; `_normalise` folds up→down |
| `close` | the final section | unchanged |

The develop rosalia and the ascend mirror are **upper-voice** changes; the bass keeps its
descending-fifths roots, so recovery still reads `sequence.*`. The existing round-trip test
(`device_schedule_roundtrip_test.py`, seeds 1000/1001 + solo) is the falsifiable gate and must
stay green after the rework. [Note, 2026-12-07: that test was deleted on 2026-08-06 (commit
ca21c0b06, the M010 roster cull). The recovery itself remains in `src/analysis/device/device_recover.py`,
driven by `tools/analysis/device_recover_cli.py`.]

---

## 8. The trace tree

### 8.1 Goal

One **single indented tree**, box-drawing connectors, read top-to-bottom == bar-to-bar. A legend
of abbreviations sits at the top. The tree shows, per device block: the **device**, its
**rules-in-scope**, its per-bar **figures** with harmony, and its **realisation** (figure family +
render counts). D003: the trace must let you debug the run without the source — so it reflects
exactly what the executor did, never a decoration.

### 8.2 Node hierarchy (frozen)

```
PIECE  <type>  <key> <mode>  <metre>  tempo=<t>  bars=<n>  seed=<s>          (root)
├─ GRAMMAR  <type>.yaml (<n_pieces> pieces)  + base_recipes.yaml            (leaf)
├─ WALK     R=<r>  lambda=<λ>[  mold=<piece>]  ->  <D.a · D.b · … · D.close> (leaf)
├─ KEY      <k@bar …>   (continuous_flow: one final PAC / interior journey) (leaf)
├─ L2br Breath plan: q=<t> felt beat <f> … | b<n> … : <tier> -- <verdict> | … (leaf, stage BR: after TEXTURE)
├─ <device block>                                                           (one per tiled block)
│   ├─ rules    <R.name{scope} …>                                           (leaf)
│   ├─ op       <cell (i,j) develop=… | pedal d^ | key A->B | solo>         (leaf)
│   ├─ b<n>  V.<figure>  <lead>-led  <k>:<numeral> <fn>  -> <family>          (one leaf per bar)
│   ├─ L2br Breath b<n>: <tier> at beat <b> …                               (BREATH, stage BR: after its bar's leaf)
│   │   …
│   └─ realise  <family>[ /span]  <c0> v0 / <c1> v1                         (one per FigurationSpec)
│  … more device blocks …
└─ <D.close block>
    ├─ rules    R.picardy{phase:close} (minor only — inactive: <mode>)
    ├─ tells    <suspension-4-3 · cadential-trill>
    └─ realise  cadence  <c0> v0 / <c1> v1
FAULTS  <e> error · <w> warning                                            (footer, flush-left)
  <bar.beat>: [<severity>] <category> -- <message>                         (one line per fault; none when e+w == 0)
SCORES  <k=v …>                                                            (footer, flush-left)
```

- `<numeral>`/`<fn>` per bar come from the harmonic grid slot at that bar (the same source as the
  retired `L2h Harmony` lines) — read at plan time, so per-bar harmony is available before render.
- Per-bar leaves carry the **plan** decision (figure, lead part, key:numeral function, family); the
  lead part prints as its formation `label:` (`Formation.label_of`, soprano/bass at every two-part
  formation, nvoice_parts.md K3). Note
  **counts** are a render fact, shown once per `FigurationSpec` on its `realise` leaf (§8.4). A
  multi-span device (e.g. `trade`) shows one `realise` leaf per span; the per-bar lead part already
  makes the carrier-swap visible bar-by-bar.
- The **FAULTS** footer names its error/warning **count**, then lists **one indented line per fault**
  (`<bar.beat>: [<severity>] <category> -- <message>`, the same rendering as the flat trace via the
  shared `tracer_faults.format_fault`) so the `.trace` explains the gate verdict without the source
  (D003). A clean piece has no fault lines, so its footer is the bare count line as before.
- **The phrase breaths** (stage BR, BR.0; `docs/Tier5_Guides/breath_and_attention.md` §5): tree mode drops the
  flat `L2br` decision lines `stamp_spans` traces, so the tree states them, read off the frozen plan's
  `FormalPlan.breath_plan` (carried from `PlanSpans.breath_plan`, the one plan-level home): the piece's ONE
  `L2br Breath plan` line -- the clock and felt beat, every phrase end in time order with its seconds, kinds,
  chord and verdict, every stretch past 30 s -- is a child of the root after TEXTURE, and each breath's
  `L2br Breath b<n>` line is a **BREATH** node in the device block whose bars hold it, right after its bar's leaf
  (a breath in no block is refused). Both are interior children, so no line the tree printed before changes. The text is `planner.phrase_breath_trace`'s, the arch's flat lines' own
  (`device_schedule/device_schedule_plan_tree_breath.py`; the D.close node moved to
  `device_schedule_plan_tree_close.py` for M008).

### 8.3 Legend (top of file, `# ` comment lines)

```
# Sérenda device-schedule trace — one indented tree; top-to-bottom == bar-to-bar.
# LEGEND
#   D.*  device (multi-bar sequencer)   V.*  figure (intra-bar gesture)   R.*  rule (constraint)
#   scope: global = every note · {phase:X} = within a phase · {device:X} = within a device
#   led  = which voice carries the running figure (soprano = high, bass = low; a swap hands it over)
#   develop: state = cell rotates in place · descend/ascend = rosalia, restates a step lower/higher
#   T / PD / D = tonic / pre-dominant / dominant function   ·   PAC = perfect authentic cadence
#   v0 / v1 = upper / lower voice   ·   st = semitones   ·   b = bar   ·   d^ = scale degree pedal
```

**As built at the parts core's K9a** (nvoice_parts.md S10.6 items 87, 94): the block is GENERATED
for the piece's formation, `tracer_tree.legend(labels=...)` over its parts' labels in part order
(`Formation.label_of`), never a constant. The `led` line names each part by its label and the
register its place gives it (the first part high, the last low, any between mid); the `v<i>` line
spells one index per part (the first upper, the last lower, any between inner). At every two-part
formation labelled soprano / bass (keyboard_2, duo_2) it is the block above, byte for byte.

### 8.4 Implementation seam

- New generic `tracer_tree.py`: a frozen `TraceNode(label: str, children: tuple[TraceNode, …])`
  and `render_tree(root) -> str` (box-drawing via `│`/`├─`/`└─`
  code-point escapes — L019 keeps source ASCII), plus the §8.3 legend (a `LEGEND` constant until
  the parts core's K9a; since then `legend(labels)`, generated from the formation's labels).
- New `device_schedule/device_schedule_plan_tree.py`: pure `build_plan_tree(...) -> TraceNode` from
  (brief, walk, blocks, figure schedule, rules-in-scope, harmonic grid). Built in `build_spans`
  and handed over via `tracer.trace_tree(root, legend)` (as built, both are made at the render seam
  by `composition_model.device_schedule_tree.emit_plan_tree`, the legend since K9a).
- `tracer_pipeline.py`: `trace_tree(root, legend)` stores both in a `TraceTreeSink(root, legend)`;
  `trace_render_span` also records per-section counts keyed by `start_bar`; `get_output()` — **if a
  tree root is present** — emits `legend + render_tree(root, counts) + FAULTS/SCORES footer`;
  **otherwise the flat lines, unchanged** for every other model. `tracer.py` (facade) +
  `NullTracer` gain the `trace_tree` no-op (Protocol parity).
- No `driver.py` change; no `FigurationSpec` provenance bloat. The tree is assembled from the walk
  (a deterministic re-derive, as the key journey and the tiling are re-derived at every seam) + the frozen
  specs + the grid.

### 8.5 Worked example (seed 1000; illustrative)

```
PIECE  fortspinnung  C major  4/4  tempo=96  bars=21  seed=1000
├─ GRAMMAR  fortspinnung.yaml (14 pieces)  + base_recipes.yaml
├─ WALK     R=0.90  lambda=1.0  ->  D.sequence.down · D.trade · D.sequence.down · D.pedal · D.close
├─ KEY      C@1   (continuous_flow: one final PAC, no interior cadence)
├─ b1-6   D.sequence.down   spin the cell down the fifths
│   ├─ rules    R.metricConsonance{global}  R.roleBraid{global}  R.noParallels{global}
│   ├─ op       cell (2,-3)  develop=descend (rosalia)
│   ├─ b1  F.subject  soprano-led  C:I  T   -> spun_gesture
│   ├─ b2  F.subject  soprano-led  C:IV PD  -> spun_gesture
│   ├─ b3  F.subject  soprano-led  C:vii D  -> spun_gesture
│   ├─ b4  F.subject  soprano-led  C:iii T  -> spun_gesture
│   ├─ b5  F.subject  soprano-led  C:vi  T  -> spun_gesture
│   ├─ b6  F.subject  soprano-led  C:ii PD  -> spun_gesture
│   └─ realise  spun_gesture  96 v0 / 12 v1
├─ b7-10  D.trade   carrier-swap: the figure hands between the voices
│   ├─ rules    R.metricConsonance{global}  R.roleBraid{global}  R.noParallels{global}
│   ├─ op       cell (2,-3)  develop=state  swap every 2 bars x12, then every 1 x9
│   ├─ b7  F.subject  soprano-led  C:V  D   -> spun_gesture
│   ├─ b8  F.subject  soprano-led  C:I  T   -> spun_gesture
│   ├─ b9  F.subject  bass-led     C:IV PD  -> spun_gesture   (hands to bass)
│   ├─ b10 F.subject  bass-led     C:vii D  -> spun_gesture
│   ├─ realise  spun_gesture /b7-8   32 v0 / 4 v1
│   └─ realise  spun_gesture /b9-10  4 v0 / 32 v1
├─ b11-16 D.sequence.down   spin the cell down the fifths
│   └─ … (as b1-6) …
├─ b17-19 D.pedal   dominant pedal (5^) — the gather into the close
│   ├─ rules    R.metricConsonance{global}  R.roleBraid{global}  R.noParallels{global}
│   ├─ op       pedal 5^ (bass F.hold), moving harmony above
│   ├─ b17 F.arpeggio  soprano-led  C:IV PD -> pedal
│   ├─ b18 F.arpeggio  soprano-led  C:vii D -> pedal
│   ├─ b19 F.arpeggio  soprano-led  C:iii T -> pedal
│   └─ realise  pedal  29 v0 / 6 v1
└─ b20-21 D.close   final PAC (home C)
    ├─ rules    R.picardy{phase:close}  (minor only — inactive: major)
    ├─ tells    suspension-4-3 · cadential-trill
    └─ realise  cadence  5 v0 / 3 v1
FAULTS  0 error · 0 warning
SCORES  smoothness=0.146  mean_interval=4.30st  harmonic_quality=0.571  key_corr=0.853
```

---

## 9. Modules & interfaces (E002 freeze; M008 ≤80 SLOC / func ≤30)

**New**

| module | responsibility |
|---|---|
| `src/device_schedule/device_schedule_grammar_recipes.py` | load+validate `base_recipes.yaml` → frozen `Recipes(figures, devices, rules)`; defensive (must-reject fixtures) |
| `src/device_schedule/device_schedule_figure_isa.py` | figure primitive → figure-family/behaviour binding table + `bind_figure()` |
| `src/device_schedule/device_schedule_device_isa.py` | device → policy table (`spin`/`pedal`/`cadence`), harmony op + realise policy; drives `_realize` |
| `src/device_schedule/device_schedule_figure_schedule.py` | planner-side per-bar figure assignment from a device recipe (A005) |
| `src/device_schedule/device_schedule_plan_tree.py` | pure `build_plan_tree(...) -> TraceNode` |
| `src/tracer_tree.py` | generic `TraceNode` + `render_tree` (box-drawing) + the §8.3 legend (`LEGEND`; `legend(labels)` since the parts core's K9a) |
| `data/grammars/device_schedule/base_recipes.yaml` | the shared figure/device/rule vocabulary (data) |

**Touched**

| module | change |
|---|---|
| `composition_model/device_schedule_model.py` | `_realize` → data-driven via `device_isa`; `resolve_total_bars` (the historical name; `body_bars` today) → clean Σ `span_bars` over the walked chain (§1.2), dropping `_DEVICE_SPAN_BARS`/`_CADENCE_ALLOWANCE_BARS`; `build_spans` builds+emits the tree; spin devices set `develop`; `sequence.up` ascends |
| `common/domain_plan.py` | `FigurationSpec.spun_develop` enum gains `"ascend"` (+ the `__post_init__` assert) |
| `figuration/figuration_spun_cell.py` | add `spin_bar_ascend` (mirror of `spin_bar_descend`) |
| `figuration/figuration_spun_gesture.py` | dispatch `spun_develop=="ascend"` → `spin_bar_ascend` |
| `tracer_pipeline.py` | `trace_tree`; record per-section counts; tree-aware `get_output` |
| `tracer.py` | `trace_tree` on the Protocol + `NullTracer` |

**Interfaces frozen**

```python
# tracer_tree.py
@dataclass(frozen=True)
class TraceNode:
    label: str
    children: tuple["TraceNode", ...] = ()
def render_tree(root: TraceNode) -> str: ...     # box-drawing, no trailing spaces
def legend(*, labels: tuple[str, ...]) -> str: ...  # the §8.3 comment block, for a formation's labels

# Tracer protocol (+ NullTracer, + PipelineTracer)
def trace_tree(self, root: "TraceNode", legend: str) -> None: ...
```

(Frozen as `LEGEND: str` and `trace_tree(self, root)` until the parts core's K9a generated the legend
from the formation, nvoice_parts.md S10.6 items 87, 94.)

---

## 10. Honesty ledger (mined vs authored; enforced vs declared)

- **Authored code (the ISA):** figure primitive → figure binding (§3); device policies (§4);
  the box-drawing serialiser; the rule *checkers* are REUSED from `piece_checker` (not
  reimplemented).
- **Data (`base_recipes.yaml`):** the figure/device/rule bindings, `expands`, scopes. For this pass
  they are **authored-as-data** (the shared vocabulary), NOT yet mined per type. The per-type
  `expands`/`figure_order` overrides are the next mining target (§11).
- **`expands` consulted vs descriptive:** consulted where a policy draws (`pedal` upper figure,
  `close` tells); descriptive for `spin` (the figure IS the invariant cell — the operator's
  conviction, not a drawn figure).
- **Rules enforced vs declared:** global rules ENFORCED by `piece_checker` (post-realisation,
  D012 tiers); `R.roleBraid`/`R.picardy` are realisation LEVERS wired where they bite; ALL rules
  are DECLARED in the grammar and SURFACED in the trace with their scope, and an inactive scope
  (`R.picardy` in a major piece) is shown as inactive — the trace never claims a rule fired that
  did not (D003).

---

## 11. Deferred (D014 — each with an escalation reference)

- **Chromatic bite in the BODY** (beyond the hard close): the body stays diatonic-fifths this
  pass; chromatic passing/suspension substrate in the develop spans is a harmonic-grammar change →
  **finding** (new, `workflow/findings/`), not silently parked.
- **Real `D.imitate`** (two-voice paired statement/answer): not in the fortspinnung transition
  matrix, so unreachable for this type; belongs to the `imitative` type → the analyser/type roadmap
  (`grammar_analyser-pivot`), tracked when that type is executed.
- **Per-type mined figure recipes** (`expands`/`figure_order` per type, overriding `base_recipes.yaml`):
  requires the analyser to emit figure recipes per type (schema §5 open mining target) → the
  device-analyser TODO.
- **Mined `span_bars` band drawn per seed** (§1.2): this pass fixes one characteristic span per
  device so R stays the unambiguous length knob; a per-seed draw from a mined `[lo, hi]` band adds
  station-length jitter → the device-analyser TODO (it does not displace R as the length knob).
- **Spins drawing varied surface figures FROM the cell** (arpeggio/scale connective tissue derived
  from the identity, per the mined `D.sequence.down` `expands`): kept as identity-only this pass to
  protect the invariant-cell conviction → a marked follow-up once cell-derived figuration exists.

---

## 12. Test plan (E003/E004 — specced before the code)

Every unit ships positive+negative technical and positive+negative musical where applicable; a
validator ships a fixture it rejects (E007).

- **`grammar_recipes` loader** — positive: `base_recipes.yaml` parses. Negative (must-reject
  fixtures): unknown figure primitive; unknown device policy; unknown rule checker; malformed scope.
- **`figure_isa`** — every figure binds to a known figure family; an unbound figure raises.
- **`device_isa`** — each device → its policy + harmony op; `sequence.up` yields `develop=ascend`,
  `sequence.down` `develop=descend` (negative: they must NOT be equal — falsifies the "seq.up
  folds onto seq.down" defect).
- **`figure_schedule`** — deterministic per seed; a `spin` device → `[F.subject]×bars`; a `pedal`
  device draws the upper figure from `expands`.
- **Length model / `body_bars`** (§1.2) — BODY bars == Σ `span_bars` over the walked
  chain minus the appended `D.close` (positive). R is the length knob (negative/monotone): over many seeds, mean length at a
  **low R** (e.g. 0.3) is strictly less than at a **high R** (e.g. 0.95) — falsifies any code path
  where length ignores R; and the degenerate R→0 piece is floored at `MIN_BODY_BARS`.
- **`spin_bar_ascend`** (musical) — positive: the rosalia moves UP per statement; negative: reject
  a fixture that stays flat/rotates (mirrors the existing descend test).
- **`plan_tree`** — structural: root children == `GRAMMAR,WALK,KEY,<blocks…>,<close>`; per-bar
  leaf count == the block's bars; `R.picardy` in-scope only under `D.close`; a major piece shows it
  inactive.
- **`tracer_tree.render_tree`** — box-drawing correctness (a known small tree → exact string);
  indentation of a 2-deep tree; the legend present; no trailing whitespace.
- **Round-trip** — the existing `device_schedule_roundtrip_test` stays green (the acceptance gate).
- **End-to-end** — `prelude_fortspinnung` seed 1000 composes 0-error; the `.trace` (a) begins with
  the legend, (b) contains one device block per walked device, (c) the close block carries the
  cadence tells.

Acceptance: round-trip green + all unit tests + the pipeline run (Bob→Chaz) + the operator's ear
on the fresh render (E008). Commit only on operator approval (no-commit-without-approval).
```

---

## 13. Implementation resolutions (2026-07-15, during build)

Where the frozen design met a hard house rule or an internal signature tension, resolved
minimally with the frozen interfaces preserved. Each is a *narrowing*, not a redesign.

- **Per-bar harmony is a LETTER chord name, never a roman numeral.** The S8.2/S8.5 examples write
  `C:I`, `C:IV`, `C:vii` for brevity, but CLAUDE.md (Musical notation) and L026 forbid roman
  numerals in output. The trace spells the slot chord's ROOT as a note letter in the local key
  (`HarmonicSlot.root_pc` -> a sharp-spelled letter, internal-default L026), e.g. `C:F PD`,
  `C:G D`; the function tag (T/PD/D) is `HarmonicSlot.function` verbatim. `HarmonicSlot.numeral`
  (roman) is not read. D003 still holds -- chord + function are legible without source.

- **The tree is built in `render_body` (with render counts baked in), not in `build_spans`
  with a serialise-time count-merge.** The counts are a render fact and the frozen
  `render_tree(root: TraceNode)` / `trace_tree(root: TraceNode)` signatures carry no counts
  channel (and `TraceNode` is deliberately music-agnostic, S8.4). Building the tree in
  `render_body` -- the model's last seam, which already tallies each span's notes and re-derives
  the walk (as the key journey and the tiling are re-derived at every seam) -- lets the realise leaves carry their `<c0> v0 / <c1> v1`
  directly, keeps both frozen signatures and the generic node untouched, and stays A005/A008-clean.
  Only the CALL SITE of `build_plan_tree` moved; no interface changed. The FAULTS/SCORES footer is
  still appended by `get_output` from the stored faults/scores (the gate runs after render).
  (The parts core's K9a later gave `trace_tree` a second argument, the legend generated from the
  formation's labels -- `trace_tree(root, legend)`, nvoice_parts.md S10.6 item 94; still no counts
  channel.)

- **`D.pedal.expands` ships as `{F.arpeggio: 100}`, not the mined `{arpeggio, scale}`.** The
  shipped pedal renderer (`figuration_pedal`) realises the arpeggio family only, so drawing
  `F.scale` and labelling a bar with it would lie about what the renderer did (D003). The mined
  richer distribution + per-bar scale figuration in the gather is deferred -> **finding 0165**
  (renumbered from 0162 at integration -- id collided with master's 0162-degree-pc-rehome).
  The distributional draw MECHANISM (`device_schedule_figure_schedule.draw_figure`) still ships + is tested (S12); the
  shipped policies use single-figure expands so the trace stays honest.

- **`D.imitate` gets a placeholder SPIN recipe.** Real two-voice imitation is deferred (S11) and
  unreachable in the fortspinnung matrix, but the ONE executor also serves the imitative TYPE,
  whose schedule emits `D.imitate`; without a recipe `body_bars` / `realise_device` throw.
  It is bound to a state spin (the prior executor's fallback) so every type still composes; the
  imitative rework re-binds it.

- **The strong-beat support gained a register band (`_SUPPORT_BAND`).** Activating the develop
  rosalia exposed a latent drift bug in the shared spun support: over a long descending-fifths
  span it walked note-by-note into the deep bass (to F1) and then leapt a 26th at the next section
  seam. The band is a PREFERENCE (after consonance, before voice-leading), so it re-octaves instead
  of plunging -- an idiomatic octave reset. `wtc_prelude` (the other spun_gesture user) is
  unaffected (its support was already in band). Fixed at source (born-in-compass), not by a leap
  cap downstream.

- **Pre-existing spun_gesture fragility left as a finding.** Across a seed/key sweep, the shipped
  spun_gesture texture has pre-existing parallel-octave faults and a figure-seat crash on narrow
  compasses (identical in state and develop mode -- NOT introduced by this rework). Filed as
  **finding 0163**; the fortspinnung seed-1000 audition target composes 0-error.

- **The spin devices realise `spun_dialogue`, not `spun_gesture` (operator ear 2026-07-15).** The
  first audition landed the LEAD but called the ACCOMPANIMENT weak -- the held one-chord-tone-per-
  strong-beat support read as a thin drone under the running figure. The spin policy's figure family
  is therefore `spun_dialogue`: the SAME cell-tiled lead (with the develop rosalia and the carrier-
  swap, via the shared `render_spun_span`) over a MOVING 8th-note peer counter-line (contrary-motion,
  passing tones, parallel-veto) -- a real two-voice invention texture. Bonus: the peer's parallel-veto
  halves the cross-seed parallel faults of finding 0163 in the spin sections. The `pedal` device keeps
  its held drone (its dominant gather is the point); `S3`/`S4` describe the held support that
  `wtc_prelude` still uses.

---

## 14. Ear-iteration 2026-07-15 (intro head + descent-break + peer sustain + veto root-fix)

Operator ear on `prelude_fortspinnung_C_1000` ("passable"): three surface asks, plus one root-cause
fix the first ask surfaced. All within the frozen interfaces; the round-trip gate stays green.

- ~~**Opening head intro (S1/S2b).**~~ **REVOKED and EXCISED 2026-08-04.** The 2026-07-15 ruling
  ("diving in with the full descending sequence is too abrupt") prepended a model-authored
  `head_descent` framing bar before the walk's devices. Its premise -- the old tiled-fifths body
  that "dove in" -- was replaced by the harmonic-grammar campaign, and the fixed bar held every
  seed's opening IDENTICAL (identical head, key-only transposition), the leading invariant behind
  the operator's "every prelude sounds the same, despite rng" (2026-08-04). Excised entirely:
  `_head_intro_spec`/`_INTRO_FAMILY`, `INTRO_BARS`/`_intro_bars()`, the `figuration_head_descent`
  family and the span mine's `reserved_bars` are all gone; the piece opens on the walk's first
  device and every non-cadence bar belongs to a walked device.

- **Develop travel (S4 spin policy).** The `_MAX_DEVELOP_RUN` (=3) cap is **RETIRED** (operator
  ruling 2026-08-13; planner_authority.md §12). It read "6 bars descending is too much" as a length
  cap and chopped a develop rosalia into ≤3-bar develop/state runs — but the real rule is narrower
  (Bach never writes three IDENTICAL bars, and a marching bar never repeats), so the cap forbade the
  very fortspinnung it meant to serve. `device_schedule_device_isa._develop_specs` now emits ONE unbroken spec that
  marches the whole span. The no-three-identical guard moved to where it belongs — the DEVELOP
  SCHEDULE draw (`planner.develop_schedule`), which caps `state` runs at two. A carrier-swap GROUND
  (`D.trade`) now draws a per-bar develop schedule (`realise_device(develop_plan=…)`) so its figure
  arpeggiates, climbs and descends across its span instead of pinning to `state`; `_trade_specs`
  emits a spec per maximal `(lead role, develop)` run, and a flat schedule is byte-identical to the
  un-planned per-role swap turns. The trace op line reports the swap turns and the develop profile
  honestly (`swap S x2, B x1, … develop descend x5, state x1, ascend x2, …`, D003).

- **Peer sustain (spun_dialogue, `figuration_spun_peer.spin_bar_peer`).** "Bar-2 bass crotchets too
  short, too much breath -- make them dotted?" The peer note formerly capped at an 8th, leaving the
  calm/syncopated rhythm patterns gappy. It now SUSTAINS to its next onset, so the calm `(0,2,4,6)`
  bar flows as crotchets, the syncopated `(0,3,4,7)` bar breathes as dotted crotchets, and the
  running `(0..7)` bar stays 8ths.

- **Root-cause fix the sustain surfaced (L017/A007).** Sustaining the peer created intervening common
  offsets the checker sees, exposing a latent parallel the peer's veto could not catch. Root cause:
  `spin_bar_peer` was the ONLY generator that hand-rolled its own D013 check (`_is_direct_perfect`) --
  attack-sampled and direction-blind -- instead of the shared authority `find_pair_parallels` /
  `is_parallel_perfect_pair` every other generator uses. Deleted the private copy and routed each peer
  candidate through `find_pair_parallels` at source (`_first_parallel_free`, mirroring
  `figuration_inner_fill.py`): the authority walks every common offset (including the sustained
  verticals), so no checker-flaggable parallel can slip through -- the leak-class is closed at the
  source, not patched per instance. The spun_GESTURE held support and the figure seam register-leap /
  narrow-compass seat crash remain **finding 0163** (a separate, pre-existing seating root cause,
  deferred by the operator 2026-07-15).

---

## 15. The cell source — MINED, per genre (operator ruling 2026-08-04)

The operator's report was *"every prelude sounds the same, despite rng"*. The diagnosis, agreed
before any code: a tune's perceived identity is its **rhythm, its contour and its seat pattern**,
and across seeds this model held all three FIXED — the authored intro bar (§14, now excised), the
figure family, and above all the cell RHYTHM. The cell came from
`subject_generator.spun_cell.generate_subject_cell`, which at prelude speed (`_PRELUDE_SPEED`
= 1/16) can enumerate only uniform `[1/16]*n` running patterns. **One rhythm identity for every
seed of every prelude.** RNG varied contour and harmonic detail — precisely the properties a
listener does not use to identify a tune.

**The 2026-07-13 cell law is RESCOPED, not revoked.** It binds SUBJECT material: an imitative
piece's subject must still come from the generator, never a raw mined head. A prelude cell is not
a subject — it is a **FIGURE**, harmony-master and tiled — so its canonical source is its slice's
own mined cell vocabulary. Every doc stating the old law was corrected in the same commit
(`spun_cell.py`, `fortspinnung.py`, `periodic.py`, `periodic_arioso.py`,
`head_from_subject.py`, `fortspinnung_circle_of_fifths.md`; `laws.md` never stated it).

**The source is a per-genre property, deliberately.** `brief.cell_source` (genre YAML, default
`subject_generator` so a silent genre is unchanged) selects; `composition_model.device_schedule_cells.draw_cell`
dispatches. `device_schedule_model` is SHARED — `invention_schedule` runs it and its cell IS a
subject — so repointing both paths would have implemented the ruling's *generalisation* rather
than the ruling. An unknown value throws naming both legal ones; falling through to a default is
how a path silently keeps a stale source through a rescope.

**`cell_kind` is the second, separate axis (2026-08-15).** `cell_source` says WHERE the cell comes
from; `cell_kind` says WHICH CONTRACT the generator is called under — `subject` (the fugal head:
kopfmotiv-zone rhythm geometry, the tunable's mandatory characteristic leap) or `figure` (a
motion-prelude cell: sized by TILING so its statement divides the bar, and requiring no leap). Two
fields rather than one because the prelude moved back onto the generator, so BOTH device_schedule
genres now generate and `cell_source` no longer discriminates them. The contract itself is
`subject_generator.spun_cell.SubjectCellRequest`, whose two preset builders are the only place a
kopfmotiv admission parameter is chosen; see `prelude_subject_spine.md`, "What landed". Default
`subject`, so a genre that says nothing — the invention included — is byte-identical.

**The vocabulary** is mined by engine **phase 12** (`analysis.device.extract_cell_vocab`) into
`data/mined/<slice>/cell_vocabulary.yaml`, promoted beside the slice's schedule grammar as
`<schedule_type>_cells.yaml`. One cell per source movement: the modal bar-figure it demonstrably
TILES, so a drawn cell is spin-capable **by provenance** rather than by construction.

**What the invariant actually is — measured, and not what the first draft assumed.** Keying the
recurring bar-cell on its exact diatonic intervals admits **0 of 96 preludes**, because Bach holds
the figure's rhythm and CONTOUR while its intervals follow the chord: BWV 846 bar 1 is G-C-E and
bar 2 is A-D-F, one figure over two harmonies. Keyed on (rhythm, contour signs) the same movement
reads **32 of its 35 bars**. So the bucket is rhythm + up/down pattern, and the emitted intervals
are the MODAL real bar inside it — an actual Bach statement, never an average of several. A second
measured correction: the admission floor is a bar COUNT (8, the engine's own `MIN_BODY_BARS`),
not a coverage ratio — a 30% ratio turned out to be a LENGTH filter, failing all five movements
over 120 bars and 16 of 17 in the 60–120 band.

**The gates the ruling kept, at draw time:** seatability (the `seats` callable, #0163) and
interest — but `no_repeat` ONLY. The enumeration-tuned tonic-cap and characteristic-leap
heuristics do not apply, because a mined cell is pre-judged by provenance exactly as #0027 ruled
for curated gestures. A metre gate keeps out a cell whose statement does not divide the composing
bar, which tiling would truncate every bar.

**The metre gate WIDENED, 2026-09-21 (#0507, operator ruling: A REPEAT MUST FIT THE BEATS).** It
lives in `composition_model/device_schedule_cell_metre.py` and reads each pool row's own
`source.metre`, which the draw loaded and dropped until then. Dividing the bar is no longer enough:
the statement's period must be commensurate with the DESTINATION's notated beat, and the two
metres' beats must be commensurate with each other. A 3/8 figure laid twice into a 3/4 bar put its
boundary at the half bar, where a triple metre has no beat — blind Bob heard *"a compound duple
pulse, 6/8 twice over, while the barline insists on three crotchets"*, and 3/4 drew 6 of its 17
reachable cells from 3/8 while **6/8 drew 15 of 17 from a metre they were not written in**. After
the gate, over `motion_preludes_cells.yaml`: 3/4 17 → 9 (all nine its own), 6/8 17 → 8 (keeping the
3/8 cells, whose double statement IS a 6/8 bar), and 4/4 15, 2/2 15, 2/4 5, 3/8 6, 9/8 7 unchanged.
No metre is emptied, so every pool's `mined_metres` palette is byte-identical. The beat grouping is
`theory.metre.beat_length` — the dotted unit in a compound metre — so the ruling's "grouping per bar
type" is read where it already lived rather than restated (L002).

`device_schedule_metre_palette.mined_metres` applies the same gate. It used to compute
`any(... for _m, c in pool)`, discarding each candidate's source metre, so a metre was offered
because SOME cell fitted its bar length rather than because a figure could legally be drawn in it —
the palette and the draw could disagree, and now cannot.

**Result:** the re-mined prelude slice offers **15 drawable cells at 4/4 carrying TEN distinct
rhythms**, against the generator's one. Five seeds compose fault-clean and differ in note count
(326–859), stepwise share (0.24–0.76) and cell currency (crotchet to semiquaver). The ear is the
gate, and it is the operator's.
