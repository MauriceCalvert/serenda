# The generative `grammar.yaml` schema — analyser ⇄ executor contract

Operator 2026-07-13. One **grammar file per genre** (mined by the analyser), one
**general-purpose executor** (genre-agnostic), used by the planner. This is A002 (one
engine) + A003 (rules are data) made real — the correction to the abandoned engine, which
hardcoded the grammar in Python. The grammar must be **generative**, not descriptive: every
entry carries enough to *become notes*, all mineable from the decorated corpus.

## 1. The model: the executor is a VM; the grammar is a program

The executor implements a small, fixed **instruction set** (three ISAs). The grammar
**binds** discovered figures/devices/rules to those instructions with **mined parameters**.
A discovery that fits no instruction adds ONE new instruction to the executor — the bounded
growth point. So: **executor = the ISA (engine); grammar.yaml = a program over it; analyser
= the decompiler** (corpus → program).

### 1a. Figure ISA — realization primitives (a figure → notes)
`broken_chord` · `scale` · `oscillate` (neighbour/turn/trill/bariolage) · `hold` ·
`suspend` · `state_subject` (realise the one drawn cell). ~6 cover the catalogue.

### 1b. Device ISA — harmonic / texture operations (arrange figures over a span)
`prolong` · `sequence`(dir, interval) · `modulate`(pivot) · `pedal`(degree) ·
`cadence`(strength, locus) · `trade`(carrier-swap) · `imitate`(interval, lag) · `solo`.

### 1c. Rule ISA — constraint checkers (enforced during realization)
`metric_consonance` · `role_braid` · `no_parallels` · `no_cross` · `subject_tail`.

## 2. Schema (top level)

**Notation.** All weights are **integers 0..100**, never decimals (readable, exact, no float
drift). A `{key: weight}` map is a **weighted distribution the executor samples with the
seed** — e.g. `currency: {16: 70, 8: 30}` means "realise this figure as **16th notes 70% of
attacks, 8th notes 30%**" (the keys are note-value denominators: 16 = 16th, 8 = 8th, 32 =
32nd). Where a group is a genuine probability distribution (a figure's `currency`/`contour`, a
device's `expands`, each predecessor's `transitions`) its weights **sum to 100**; independent
weights (e.g. `picardy: 40`) need not. Every distribution is **mined** from the decorated
instances (the RHY / contour / bar labels).

```yaml
grammar:
  meta:        {name, genre, corpus, n_pieces, mode: minor|major|both, metre, provenance}
  key_plan:    ...      # the tonal journey model (mode-conditioned)
  subject:     ...      # how the per-piece cell is drawn (the one mined motif the piece spins)
  figures:       {<V.name>: <figure-recipe>, ...}
  devices:     {<D.name>: <device-recipe>, ...}
  rules:       {<R.name>: <rule-binding>, ...}
  schedule:    ...      # device Markov chain + phase positions (the chronology)
```

### figure-recipe (binds a figure to a Figure-ISA primitive + mined params)

**Honest-signal reduction (#0293, 2026-08-14).** As IMPLEMENTED, the overlay ships **`currency`
alone** (plus the restated `evidence.currency_censored`) — the one field free of the classifier's
shape predicate and the one that separates repertoires. The SHAPE fields (`contour`, `direction`,
`axis_interval`, `notes_per_run`) are **authored in `base_recipes.yaml`**, shared, NOT mined:
measured 10× apart in slice size two repertoires return the same numbers, so they are pinned by the
classifier's constants (`RUN_MIN`/`LEAP_SEMITONES`/`_TURN_MAX`/`_NEIGHBOUR_MAX`) — a characteristic
of the realise primitive, not a measurement. The classifier's shape diagnostics are reported under
`evidence.classifier_diagnostics` for inspection, never as a distribution the realizer picks from.
The schema example below keeps the shape keys to show their grammar; read them as authored-in-base,
currency-in-overlay.

**Where the implementation puts these (2026-08-05; #0293).** The unified `grammar:` above is split
across three files: `base_recipes.yaml` (shared, authored — the figure→primitive binding AND the
shape params, the devices and the rules), `figure_recipes.yaml` (the mined CURRENCY distribution),
and the per-slice `<slice>.yaml` (`meta` + `schedule` + `members`). The mined currency is **per
slice**, on the same argument `span_bars` won: a slice that has been figure-mined states a top-level
`figures:` span in its own grammar file and that overlay wins **entire**; a slice that states none
reads the shared `figure_recipes.yaml`, which is not an authored default but *another slice's* mine
(the preludes workset). Mixing two slices' currency inside one piece — whether per file or per
figure — is the deleted classifier's collision at a different grain, so the override is
all-or-nothing rather than per-figure the way `span_bars` is per-device. `inventions` and
`motion_preludes` (the prelude genre's `schedule_type`) carry one; the `preludes` slice reads the
shared file. Resolution: `device_schedule_vm_route._overlay_path`, which delegates to
`device_schedule_grammar_attribution.overlay_path`. Only the mined
CURRENCY moves — `realize` and the authored shape stay single-sourced in `base_recipes.yaml`, and the
loader asserts the two agree wherever both state `realize`.
```yaml
F.arpeggio:
  realize: broken_chord           # the primitive
  currency: {16: 70, 8: 30}       # note-value mix (mined): 70% 16ths, 30% 8ths
  pitch_source: chord_tones
  motion: leap
  contour: {up: 40, down: 30, arch: 30}
  span_beats: [1, 2]
F.trill:      {realize: oscillate, pitches: two_adjacent, currency: {32: 100}, span_beats: [1,2]}
F.suspension: {realize: suspend, prep: held, resolve: down_step, on: strong_beat}
F.hold:       {realize: hold, currency: {4: 50, 2: 30, 1: 20}, pitch_source: chord_tone}
F.scale:      {realize: scale, motion: step, currency: {16: 70, 8: 20, 32: 10}, direction: {up: 50, down: 50}}
F.subject:    {realize: state_subject}   # the drawn cell; contour/rhythm come from `subject`
```

### device-recipe (figure payload + harmonic behaviour + figure-order)
```yaml
D.sequence.down:
  harmony:   {op: sequence, direction: down, interval: {fifth: 60, step: 40}, units: [2,4]}
  expands:   {F.arpeggio: 34, F.scale: 29, F.suspension: 20, F.hold: 17}    # sums to 100
  figure_order: [V.neighbour, F.arpeggio, F.scale, F.suspension]   # mean rel-pos order
  span_bars: [2, 6]
D.close:
  harmony:   {op: cadence, strength: {authentic: 80, half: 20}, locus: home, picardy: if_minor}
  expands:   {F.suspension: 40, F.scale: 40, F.arpeggio: 15, F.trill: 5}
  figure_order: [F.trill, F.suspension, F.scale, F.arpeggio]       # dissonance -> descent -> final chord
  span_bars: [1, 3]
D.pedal:  {harmony: {op: pedal, degree: {5: 60, 1: 40}}, expands: {...}, span_bars: [2,4]}
D.imitate:{harmony: {op: imitate, interval: {octave: 75, fifth: 25}, lag_bars: [1,2]}, expands: {F.subject: 100}}
D.trade:  {harmony: {op: trade}, expands: {...}, swap_period_bars: 3, swap_halves_at: 0.65}
```

### rule-binding
```yaml
R.metricConsonance: {enforce: metric_consonance, scope: global}
R.roleBraid:        {enforce: role_braid, hold_cap_16ths: 4, scope: global}
R.noParallels:      {enforce: no_parallels, scope: global}
R.suspensionChain:  {enforce: suspension_chain, scope: {device: D.close}}   # local to a device
R.picardy:          {enforce: raise_final_third, scope: {phase: close}}     # local to a phase
```
**Rules are NOT all piece-level** — that was an artefact of how I *defined* the category
("pervasive substrate") and how the discovery prompt asked for it, so every discovered rule
came back with no bars. That's an assumption, not a finding. A constraint has a **`scope`**:
- `global` — enforced at every note (`metric_consonance`, `no_parallels`, `role_braid`);
- `{phase: X}` — only inside a phase (a Picardy third only at the close);
- `{device: X}` — only inside a device (a suspension-chain only within `D.close`).
`global` is the default and the common case, but the schema must carry scope so a local
constraint isn't wrongly applied everywhere. (Re-running discovery with a scope question is a
TODO — the current catalogue's rules are provisionally all `global`.)

### schedule (the device chain — a length-controlled walk, ONE grammar PER SLICE)

**One grammar.yaml per SLICE**, named for the slice it was mined from and stamped with that slice
and the corpus (operator 2026-08-02, superseding the per-TYPE rule of 2026-07-14).

The rule this replaces read: *"one grammar.yaml per prelude TYPE, not one per 'prelude' — the
54-piece pool splits into ≥5 types with distinct device vocabularies (imitative [always
`D.imitate`], solo/moto-perpetuo [always `D.solo`], fortspinnung [always `D.trade` +
`D.sequence.down`], cadential-miniature [~1–2 devices], figural); a pooled schedule averages
incompatible forms."* The five were not forms. Each was a predicate over the DETECTOR's own
eight-token vocabulary, assigned by an if-chain that was closed, total (`figural` was the
else-branch) and order-dependent; and the names collided across genres — a slice of inventions
came out labelled with prelude names and would have overwritten the prelude files it shared them
with. Sub-families are DISCOVERED by the analysis workflows, with members and adversarial
verification, not asserted by four predicates.

`meta.slice` and `meta.corpus` are therefore mandatory: `members[].piece_id` are movement ids, a
canonical rebuild reassigns them, and a stale id RESOLVES to different music rather than failing
(#0204). **Mode stays a weighting** inside each slice — never a separate grammar.

```yaml
schedule:
  # start + transitions are the FULL-EMPIRICAL mined bigram COUNTS (integers = raw counts, NOT
  # percentages, NOT tidied to sum to 100). START = the first-device distribution; END is a
  # real successor. The walk normalizes each row at sample time. (Counts below = the pooled 54,
  # shown for shape; each SLICE ships its own, mined from that slice.)
  start: {D.trade: 15, D.sequence.down: 12, D.pedal: 11, D.imitate: 8, D.solo: 4, D.modulate: 2, D.sequence.up: 1, D.close: 1}
  transitions:
    D.imitate:       {D.trade: 5, D.pedal: 2, D.solo: 1, D.sequence.up: 1, D.sequence.down: 1}
    D.trade:         {D.sequence.down: 15, D.close: 7, D.pedal: 6, D.modulate: 2, D.imitate: 1, D.solo: 1}
    D.sequence.down: {D.close: 15, D.pedal: 9, D.modulate: 8, END: 4, D.trade: 4, D.solo: 1}
    D.pedal:         {D.close: 14, D.sequence.down: 5, D.modulate: 4, D.solo: 3, D.trade: 3, D.sequence.up: 2, D.imitate: 1}
    D.modulate:      {D.close: 7, D.sequence.down: 4, D.trade: 2, D.pedal: 2, END: 2, D.solo: 1}
    D.solo:          {D.close: 5, D.sequence.down: 3, D.pedal: 2, END: 1, D.modulate: 1}
    D.sequence.up:   {D.trade: 3, D.solo: 1}
    D.close:         {END: 47, D.sequence.down: 1, D.modulate: 1}
  R: 0.90     # repeatability — the LENGTH knob (below); per-slice default, mined-tuned
  # OPTIONAL, and the slice's own measurement: how many bars each device RUNS, overriding the
  # shared authored base_recipes.yaml PER DEVICE (absent, or missing a device, the base stands).
  # An EPISODE's span is the median of its consecutive RUNS, never the min–max envelope; the
  # slice's GROUND device — the one detected across nearly the whole movement, `D.trade` at a
  # median 95.5% over the fifteen inventions — takes the median RESIDUAL instead, because under
  # a partition model the ground is what the episodes leave. A device whose detector reports a
  # POINT rather than a duration (`D.imitate`, `D.close`) is declined and says so in the comments.
  span_bars: {D.trade: 19, D.sequence.down: 3, D.sequence.up: 3, D.modulate: 2, D.solo: 1}
```
`phases` and a `length_bars` band are GONE: phases were a mislabel of the opening texture, not a
gate (the corpus opens on `D.trade` 28% because the decorator tags the running texture, not a
literal carrier-swap — the device self-primes via its own opening figure), and length is emergent
from R, not a fixed band.

#### R — the length knob (replaces the length band)
Length is neither specified nor drawn from a band; a piece composed on a random subject has a
random length, governed by ONE knob **R ∈ [0, 1)** (repeatability). At each transition the
running chance of CONTINUING to develop is multiplied by R (so after *k* transitions the
continue-probability is `R^k`); when the walk stops continuing it goes to `D.close → END`.
- **R → 0** short (close almost at once); **R → 1** long (many stations, revisiting); **R = 1
  is forbidden** (never terminates — hence the strict `< 1`).
- Monotone and self-limiting: the `R^k` decay caps the tail — no runaway (0 in 40k sim walks).
- R **auto-fixes device coverage**: raising R lengthens the develop phase and lifts each
  device's incidence to the corpus level, so no separate "don't close too early" gate is needed.
  On the pooled corpus R≈0.9 reproduces the mined device frequencies (seq.down 72 vs 76, trade
  60 vs 59, pedal 64 vs 59). Each type carries its own mined-tuned default R.
- NB the naive **per-edge decay** reading ("halve the taken edge") is INERT on a
  close-attracting matrix — the walk ends before any edge is revisited enough to decay; R must
  act on the continue/close decision, not on the taken edge.

#### λ — one BWV ↔ full type variety (the fidelity/variety dial)
A single BWV mined alone gives a DEGENERATE schedule (each transition seen once → probability 1
→ a deterministic path). Blending several pieces and perturbing one piece are the SAME axis: a
mixing weight **λ ∈ [0, 1]** between a chosen piece's degenerate table and the type-aggregate
table, per edge: `W(λ) = (1−λ)·W_piece + λ·W_type`.
- **λ = 0** reproduce that piece's FORM ("in the mold of BWV X") — many melodically distinct
  pieces (the subject is freshly generated each seed) sharing X's device skeleton.
- **λ = 1** full type variety.
- `0 < λ < 1` variations on X drifting toward the genre norm (every intermediate stays
  stylistically valid — it perturbs TOWARD the type, not toward noise).
- **"Close to a BWV" means its FORM, no more** (operator 2026-07-14): the schedule pins the
  device sequence + idiom + proportions, never the subject / harmony / figuration — those stay
  generated. A recognizable near-copy is explicitly OUT of scope (it would require pinning the
  subject, which violates the random-subject law).

### key_plan (mode-conditioned tonal journey)
```yaml
key_plan:
  minor: {away_poles: {relative_major: 60, minor_dominant: 40}, cadence: picardy_allowed}
  major: {away_poles: {dominant: 70, relative_minor: 30}}
```

## 3. The executor loop (what runs the YAML)

```
# PLANNER (RNG here, A005): produces the plan, frozen; realization is a pure function of it.
W       = (1-λ)·piece_table + λ·type_table          # λ dial (default λ=1: full type variety)
plan    = []; cur = sample(W.start, seed); m = 1
while cur not in {D.close, END}:
    plan.append(cur); m *= R                         # R = the length knob (running continue chance)
    if random(seed) < m and cur has develop successors:
        cur = sample(develop successors of cur, seed) # keep developing
    else:
        cur = D.close                                 # stop -> cadence
plan.append(D.close)
harmony = fold each device's harmony op along the plan -> a chord/key per bar (the grid)
subject = subject_generator (LAW: the one GENERATED cell; the piece spins it)
# REALIZATION (deterministic): drive the shared renderers, one ISA op per device
for device in plan:
    sequence.down -> descending-fifths grid + figuration ; pedal -> pedal figure ;
    trade -> carrier-swap figuration ; solo -> single-voice figuration ;
    modulate -> key move ; imitate -> subject statement + answer ; close -> cadence
enforce rules (metric_consonance, role_braid, no_parallels) as constraints
```
Deterministic given `(grammar, seed, key, mode, R, λ)` — A005. ONE executor; the TYPE is
selected purely by which `grammar.yaml` is loaded.

## 4. Contracts & tests

- **Round-trip (the acceptance gate):** executor(grammar, seed) → a piece; analyser(piece) →
  a grammar; the two grammars must match within tolerance. This is an *objective* gate that
  the ear-oracle problem does not block.
- **Every field is mineable** (the analyser must emit each) OR **authored once** (a genre
  default). No field the analyser cannot fill and no field the executor ignores — the schema
  is the exact intersection of what the corpus yields and what generation needs.
- **ISA growth is explicit:** a discovered pattern with no primitive is a logged
  `TODO(primitive)` — the schema never silently drops it.

## 5. What is mined vs authored (honesty ledger)
- **Mined from the decorated corpus:** every distribution — figure currencies/contours, device
  payloads + figure-order + harmonic op, the schedule transitions + phases, key_plan poles,
  span bands. (We already have the schedule/figure-order/hierarchy; the figure *recipes* are the
  new mining target — each figure's pitch/rhythm params from its decorated instances.)
- **Authored once (per executor, not per genre):** the ISA primitives themselves and the
  rule checkers — the engine's fixed vocabulary.
- **Open:** whether a grammar is per-mode (two files) or mode-conditioned (one file with
  major/minor weights). Draft assumes **one file, mode-conditioned** (§meta.mode=both).
