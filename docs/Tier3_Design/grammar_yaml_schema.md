# The generative `grammar.yaml` schema — analyser ⇄ executor contract

Operator 2026-07-13. One **grammar file per genre** (mined by the analyser), one
**general-purpose executor** (genre-agnostic), used by the planner. This is A002 (one
engine) + A003 (rules are data) made real — the correction to the abandoned engine, which
hardcoded the grammar in Python. The grammar must be **generative**, not descriptive: every
entry carries enough to *become notes*, all mineable from the decorated corpus.

## 1. The model: the executor is a VM; the grammar is a program

The executor implements a small, fixed **instruction set** (three ISAs). The grammar
**binds** discovered verbs/devices/rules to those instructions with **mined parameters**.
A discovery that fits no instruction adds ONE new instruction to the executor — the bounded
growth point. So: **executor = the ISA (engine); grammar.yaml = a program over it; analyser
= the decompiler** (corpus → program).

### 1a. Verb ISA — realization primitives (a verb → notes)
`broken_chord` · `scale` · `oscillate` (neighbour/turn/trill/bariolage) · `hold` ·
`suspend` · `state_subject` (realise the one drawn cell). ~6 cover the catalogue.

### 1b. Device ISA — harmonic / texture operations (arrange verbs over a span)
`prolong` · `sequence`(dir, interval) · `modulate`(pivot) · `pedal`(degree) ·
`cadence`(strength, locus) · `trade`(carrier-swap) · `imitate`(interval, lag) · `solo`.

### 1c. Rule ISA — constraint checkers (enforced during realization)
`metric_consonance` · `role_braid` · `no_parallels` · `no_cross` · `subject_tail`.

## 2. Schema (top level)

**Notation.** All weights are **integers 0..100**, never decimals (readable, exact, no float
drift). A `{key: weight}` map is a **weighted distribution the executor samples with the
seed** — e.g. `currency: {16: 70, 8: 30}` means "realise this verb as **16th notes 70% of
attacks, 8th notes 30%**" (the keys are note-value denominators: 16 = 16th, 8 = 8th, 32 =
32nd). Where a group is a genuine probability distribution (a verb's `currency`/`contour`, a
device's `expands`, each predecessor's `transitions`) its weights **sum to 100**; independent
weights (e.g. `picardy: 40`) need not. Every distribution is **mined** from the decorated
instances (the RHY / contour / bar labels).

```yaml
grammar:
  meta:        {name, genre, corpus, n_pieces, mode: minor|major|both, metre, provenance}
  key_plan:    ...      # the tonal journey model (mode-conditioned)
  subject:     ...      # how the per-piece cell is drawn (the one mined motif the piece spins)
  verbs:       {<V.name>: <verb-recipe>, ...}
  devices:     {<D.name>: <device-recipe>, ...}
  rules:       {<R.name>: <rule-binding>, ...}
  schedule:    ...      # device Markov chain + phase positions (the chronology)
```

### verb-recipe (binds a verb to a Verb-ISA primitive + mined params)
```yaml
V.arpeggio:
  realize: broken_chord           # the primitive
  currency: {16: 70, 8: 30}       # note-value mix (mined): 70% 16ths, 30% 8ths
  pitch_source: chord_tones
  motion: leap
  contour: {up: 40, down: 30, arch: 30}
  span_beats: [1, 2]
V.trill:      {realize: oscillate, pitches: two_adjacent, currency: {32: 100}, span_beats: [1,2]}
V.suspension: {realize: suspend, prep: held, resolve: down_step, on: strong_beat}
V.hold:       {realize: hold, currency: {4: 50, 2: 30, 1: 20}, pitch_source: chord_tone}
V.scale:      {realize: scale, motion: step, currency: {16: 70, 8: 20, 32: 10}, direction: {up: 50, down: 50}}
V.subject:    {realize: state_subject}   # the drawn cell; contour/rhythm come from `subject`
```

### device-recipe (verb payload + harmonic behaviour + verb-order)
```yaml
D.sequence.down:
  harmony:   {op: sequence, direction: down, interval: {fifth: 60, step: 40}, units: [2,4]}
  expands:   {V.arpeggio: 34, V.scale: 29, V.suspension: 20, V.hold: 17}    # sums to 100
  verb_order: [V.neighbour, V.arpeggio, V.scale, V.suspension]   # mean rel-pos order
  span_bars: [2, 6]
D.close:
  harmony:   {op: cadence, strength: {authentic: 80, half: 20}, locus: home, picardy: if_minor}
  expands:   {V.suspension: 40, V.scale: 40, V.arpeggio: 15, V.trill: 5}
  verb_order: [V.trill, V.suspension, V.scale, V.arpeggio]       # dissonance -> descent -> final chord
  span_bars: [1, 3]
D.pedal:  {harmony: {op: pedal, degree: {5: 60, 1: 40}}, expands: {...}, span_bars: [2,4]}
D.imitate:{harmony: {op: imitate, interval: {octave: 75, fifth: 25}, lag_bars: [1,2]}, expands: {V.subject: 100}}
D.trade:  {harmony: {op: trade}, expands: {...}, swap_period_bars: 3}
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

### schedule (the device chain — Markov + chronology)
```yaml
schedule:
  # phases = named groups of the schedule; a rule's {phase: X} scope refers to these.
  phases: {state: [D.imitate], develop: [D.trade, D.sequence.down, D.pedal, D.modulate, D.solo], close: [D.close]}
  start:  {D.trade: 28, D.sequence.down: 22, D.pedal: 20, D.imitate: 15, D.solo: 7, D.modulate: 4, D.sequence.up: 2, D.close: 2}
  # REAL mined transition % (every successor, incl. END); integer rounding may make a row
  # total 99-101 -- the executor normalizes. NOT hand-tuned to sum to 100.
  transitions:
    D.imitate:       {D.trade: 50, D.pedal: 20, D.solo: 10, D.sequence.up: 10, D.sequence.down: 10}
    D.trade:         {D.sequence.down: 47, D.close: 22, D.pedal: 19, D.modulate: 6, D.imitate: 3, D.solo: 3}
    D.sequence.down: {D.close: 37, D.pedal: 22, D.modulate: 20, END: 10, D.trade: 10, D.solo: 2}
    D.pedal:         {D.close: 44, D.sequence.down: 16, D.modulate: 12, D.solo: 9, D.trade: 9, D.sequence.up: 6, D.imitate: 3}
    D.modulate:      {D.close: 39, D.sequence.down: 22, D.trade: 11, D.pedal: 11, END: 11, D.solo: 6}
    D.solo:          {D.close: 42, D.sequence.down: 25, D.pedal: 17, END: 8, D.modulate: 8}
    D.sequence.up:   {D.trade: 75, D.solo: 25}
    D.close:         {END: 96, D.sequence.down: 2, D.modulate: 2}
  length_bars: {min: 12, max: 40}      # the genre's length band
```

### key_plan (mode-conditioned tonal journey)
```yaml
key_plan:
  minor: {away_poles: {relative_major: 60, minor_dominant: 40}, cadence: picardy_allowed}
  major: {away_poles: {dominant: 70, relative_minor: 30}}
```

## 3. The executor loop (what runs the YAML)

```
plan   = walk schedule from START, sampling transitions with `seed`, to D.close→END
harmony = fold each device's `harmony` op along the plan -> a chord/key per bar (the grid)
draw the piece `subject` from the subject generator (LAW: the one mined cell)
for device in plan:
    for verb in device.verb_order (payload-weighted):
        realise verb via its primitive onto (this bar's harmony, register, active voice)
    apply device.harmony/texture op (sequence transpose, pedal, trade carrier, imitate answer)
assemble two voices; enforce rules (metric_consonance, role_braid, no_parallels) as constraints
```
Deterministic given `(grammar, seed, key, mode, length)` — A005.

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
- **Mined from the decorated corpus:** every distribution — verb currencies/contours, device
  payloads + verb-order + harmonic op, the schedule transitions + phases, key_plan poles,
  span bands. (We already have the schedule/verb-order/hierarchy; the verb *recipes* are the
  new mining target — each verb's pitch/rhythm params from its decorated instances.)
- **Authored once (per executor, not per genre):** the ISA primitives themselves and the
  rule checkers — the engine's fixed vocabulary.
- **Open:** whether a grammar is per-mode (two files) or mode-conditioned (one file with
  major/minor weights). Draft assumes **one file, mode-conditioned** (§meta.mode=both).
