# prelude_planner — frozen interfaces (E001/E002)

Status: interfaces frozen 2026-07-03. Implements
[`../Tier3_Design/prelude_planner_design.md`](../Tier3_Design/prelude_planner_design.md)
(§4 recipe, §8 build order, §10 head gate) as a planner layer above the built
Fortspinnung engine (`src/figuration/fortspinnung/`). The engine's existing
surface (`render_period`, the S1 repro golden, the production recipe) is
untouched; the planner is a new, parallel path the operator auditions before
any production switch (ear-gate).

## The one representation

**A planned prelude is a flat stream of per-key engine steps.** Everything the
design names — the wheel, the bend (§4e), the interior-homecoming refusal
(§4f), the doorstep lock, the connectors (§4d), the intensity arch (§4g) — is
compiled into this one vocabulary; the executor is a thin deterministic loop.

```python
@dataclass(frozen=True)
class PlanStep:            # plan.py
    key_pc: int            # 0-11: the key this chord is heard in
    mode: str              # "major" | "minor"
    step: EngineStep       # the existing engine vocabulary (degree/bass/follow/seventh)
    intensity: str         # the second voice's density at this chord (the arch, §4g)
    solo: bool             # opening flourish: second voice tacet (prefix only)
```

The modulation insight (§4e, "slide the window"): the applied dominant needs no
chromatic machinery — D major in C *is* `{chord: 5, seventh: true}` in G. A
bend is a re-keyed tail, and `scale.chord_pcs` in the new key supplies the new
note (F#) diatonically.

## Modules (all new modules <= 80 SLOC, M008; pure, no RNG, A005/A008)

### keys.py — the map (circle of fifths)
- `Key(NamedTuple)`: `pc: int`, `mode: str`.
- `fifths_index(key: Key) -> int` — key-signature position (sharps positive;
  minor via its relative major: Am=0, Em=1, Dm=-1).
- `clicks(a: Key, b: Key) -> int` — circular distance on the 12-position map;
  the §4c travel-cost metric (C..G=1, C..D=2, C..E=4, C..Em=1).
- `dominant_pc(key: Key) -> int` — degree-5 pitch class (the bend alignment).

### head_gate.py — §10 settled recipe, clauses 1-3
- `WalkMetrics(NamedTuple)`: `distinct: int`, `direction_changes: int`,
  `immediate_repeat: bool`.
- `walk_metrics(*, head, key_pc, mode, engine, reg) -> WalkMetrics` — rides the
  head over the engine circle's chords whose span intersects bar 1
  (`i * span < 1`), via the engine's own `ride_figure` (the score *is* the
  render), trimmed to notes with onset < 1 whole note. Distinct = unique MIDI
  count; direction_changes = sign flips of consecutive nonzero deltas;
  immediate_repeat = any consecutive equal MIDI.
- `passes_gate(m: WalkMetrics) -> bool` — `distinct >= DISTINCT_FLOOR (10) AND
  direction_changes >= TURNS_FLOOR (5) AND not immediate_repeat`. Two floors
  ANDed — never a product, never maximised (§10).
- `good_keys(*, head, keys, engine, reg) -> tuple[Key, ...]` — the per-head
  usable-key set (§10: keys are per-head; robustness is the wrong filter).

### head_space.py — generated heads (§10: mined ⊆ generated)
- `enumerate_heads(*, notes: int) -> tuple[HeadGesture, ...]` — all `5^(N-1)`
  up/down/stay patterns as running-16th `HeadGesture`s; moves encoded in the
  mined raw-interval units so `ride_figure` treats them identically:
  `+/-10` (a real move, >= leap_threshold 7 -> +/-2 rungs), `+/-5` (a sub-step
  inflection -> +/-1 rung), `0` (stay). Deterministic order (base-5 counting);
  names `gen5_00312`-style (digits = moves).

### journey.py — §4b-c projection + navigability
- `head_outline(*, head, home: Key, reg) -> tuple[int, ...]` — the distinct
  scale degrees the head's walk visits on the HOME chord (ride_figure on the
  tonic triad), in first-visit order, tonic excluded. Triadic heads yield a
  subset of {3, 5}.
- `project_journey(*, head, home: Key, reg) -> tuple[Key, ...]` — the hidden
  repetition: `(home, *stations, home)`; a station is the diatonic triad key
  on an outline degree, quality from the NATURAL mode (major: 3->minor,
  5->major; minor: 3->major relative, 5->minor dominant).
- `navigability(journey: tuple[Key, ...]) -> int` — sum of `clicks` between
  consecutive keys (lower = cheaper; §4c's one-number head score).

### plan.py — the compiler (§4d-g)
- `PlanStep` (above).
- `compile_prelude(*, journey, engine, repeats, solo_chords, dialogue: bool)
  -> tuple[PlanStep, ...]`:
  - each leg spins its key's wheel `repeats` times;
  - interior legs: in the last spin, find the LAST circle step rooted on the
    NEXT key's TONIC (the arrival — supplied by the next leg's opening chord)
    and replace the step before it with `EngineStep(degree=5, seventh=True)`
    in the next key (the bend). Arrival-alignment, not dominant-root
    alignment, is what lets a minor key bend to its relative major (the
    harmonic-minor wheel has no subtonic root; ii of Em under the bend
    becomes D7 — the same chord over the subtonic). Asserts the alignment
    exists — a hop the wheel cannot bend to needs a connector (L021 message
    says so);
  - the FINAL leg's last spin drops the circle's closing tonic step and flows
    into the ending lock (engines.yaml `ending.lock`: the Ponte, V7 <-> I6/4
    over a bass-5 pin, in the final key) — interior homecomings refused, one
    arrival (§4f);
  - the arch (§4g) assigns `intensity` per step: a half-sine over the allowed
    ladder — dialogue mode `("held", "sparse")` (operator: follower never
    broken), static mode `("held", "sparse", "broken")` — peaking at the lock's
    first step, falling to `held` across the lock (the thinning into the
    close). `solo` marks the first `solo_chords` steps.
- `compile_connector(*, name, from_key: Key, count) -> tuple[PlanStep, ...]` —
  a connector (engines.yaml `connectors`) is a V7->I cell replicated across
  keys stepping by `semitones` per repetition (Monte +2, Fonte -2), expressed
  as PlanSteps in each visited key. For hops the wheel cannot bend to (§4d).

### prelude.py — the executor (deterministic, A005)
- `render_prelude(*, plan, head, reg, chords_per_lead, follower_by_step: bool,
  base) -> tuple[list[PeriodEvent], Fraction]` — one loop over `plan` calling
  `period.render_chord` (the existing per-chord renderer, made public) with
  each step's key/mode/intensity; then `period.close_pac` in the final key —
  the held tonic with the SOPRANO ON THE TONIC pc (a true perfect arrival;
  `close_tonic`'s nearest-anchor rung may land on the fifth and stays as the
  S1-golden placeholder). Threads `PeriodThreads` across the whole stream;
  register arch spans the full plan (`steps=len(plan)`).

### full_prelude.py — one complete full-length prelude (the grand tour)
- `grand_journey(home) -> tuple[Key, ...]` — the wheel raised to the PIECE
  scale: `(home, vi, ii, V)` in major / `(home, III, iv, v)` in minor, a
  descending-fifths tour of related keys ENDING ON THE DOMINANT. Home does not
  recur in the journey; the lock supplies its single return.
- `gated_head(*, journey, notes) -> HeadGesture` — the generated head that
  sings MOST STRONGLY across every key the journey touches (and home, the PAC
  key): clears the gate in all, and among those maximises the weakest key's
  `distinct + turns` margin. Throws when none does (L021).
- `compose_full_prelude(*, home, journey=None, notes=5, repeats=3,
  final_repeats=2, solo_chords=3, chords_per_lead=4) -> (events, plan, head,
  end)` — compiles the tour with `lock_key=home` so home is tonicised only at
  the PAC; interior legs spin `repeats`, the dominant approach `final_repeats`.
  The "no cadence but the PAC" guarantee: the tour ends on the dominant, its
  closing tonic is dropped (ends on V/V), and the lock (V7 of home over the
  dominant pedal) makes the one arrival -- there is no interior V-I onto home.
- CLI: `tools/prelude_audition.py --mode full --home C --notes 7 --repeats 3`.

### The single-arrival structure (compile_prelude `lock_key`)
`compile_prelude` gained `lock_key: Key | None` (default = the journey's last
key -- the short home-ending prelude, unchanged). The full composer passes
`lock_key=home` with a dominant-ending journey, which is what makes the whole
span a single arrival. `_spin` elides the wheel's repeated boundary tonic
across `repeats` (the seam no longer re-strikes the tonic -- it flows I -> IV);
`final_repeats` sizes the last leg alone.

### planner_audition.py — the audition shell (imperative edge)
- `planned_batch_events(*, notes: int, dialogue: bool, repeats) ->
  list[PeriodEvent]` — for each audition key: the gated generated pool
  (`enumerate_heads` x `passes_gate` in the key AND its projected journey's
  keys), heads drawn by even spacing; journey projected per head; plan
  compiled; rendered. Deterministic.
- `planned_batch_bytes(...) -> bytes` — via the serialisation shared with
  `audition.py` (`events_to_midi_bytes`, extracted byte-identically from
  `batch_midi_bytes`).
- CLI: `tools/prelude_audition.py --mode planner` (existing tool, new mode).

## engines.yaml additions (A003: rules are data)

```yaml
ending:
  lock:                       # the Ponte / doorstep lock (§4f), final key
    - {chord: 5, bass: 5, seventh: true}
    - {chord: 1, bass: 5}
    - {chord: 5, bass: 5, seventh: true}
    - {chord: 1, bass: 5}
    - {chord: 5, bass: 5, seventh: true}
connectors:
  monte: {cell: [{chord: 5, seventh: true}, {chord: 1}], semitones: 2}
  fonte: {cell: [{chord: 5, seventh: true}, {chord: 1}], semitones: -2}
```

Loaders in `plan_data.py` (split from `engine.py` for M008):
`load_ending_lock() -> tuple[EngineStep, ...]`,
`load_connector(name) -> Connector(cell, semitones, modes)` — defensive
parsing via `engine.parse_step` and the public `engine.yaml_section` seam.

## period.py changes (existing module, behaviour-preserving)

`_render_chord` -> `render_chord`, `_PeriodThreads` -> `PeriodThreads`,
`_close` -> `close_tonic` (public: the planner executor reuses them; A007 —
no forked render loop). `render_period` keeps its exact behaviour: the S1
repro golden and all existing tests stay byte-identical.

## What stays untouched (the ear-gate)

`render_period`, `audition.batch_*`, the production recipe and its guards, the
s1_low golden. The planner is reachable only through the new
`planner_audition` path and `--mode planner`; the production default switches
only after the operator auditions (dont-merge-ear-gated rule: built and
committed on `s/prelude-planner`, not merged).

## Test acceptance (E003/E004; each new test module <= 80 SLOC)

- `prelude_head_gate_test.py` — positive: a wide-turning pattern passes;
  negative-musical REJECT FIXTURES: a bouncer (leap-out-snap-back), a smooth
  one-direction sweep, a unison-bearing head (§10's three fixture classes);
  falsifiability: the gate fails each for the named clause. Per-key: a head
  passing in one key and failing in another exists (keys-are-per-head).
- `prelude_journey_test.py` — a leap-to-fifth head projects (home, dominant,
  home); an outline touching 3 adds the station; navigability(C,G,C)=2;
  distant journeys score higher; head_space: `5^(N-1)` count, all-16th, raw
  values in {-10,-5,0,5,10}.
- `prelude_plan_test.py` — the bend seam step is degree 5 + seventh in the
  NEXT key and its chord pcs contain the new key's leading tone (F# for C->G);
  after leg 1 no step sounds in the home key until the final leg; the final
  wheel's closing tonic is dropped; the lock follows (V7/I6-4 over bass 5);
  connectors: fonte keys fall a whole step per cell, monte climbs (falsifiable:
  a plan without the bend keeps Dm and trips the leading-tone assert).
- `prelude_render_test.py` — the executor renders a two-key plan: events exist
  in both keys' scales either side of the seam; the piece's LAST event pair is
  the held tonic of home (the single PAC); arch: the second voice's densest
  chord lies at the lock entry and the final chords thin to held; a flat vs
  arched plan renders different bytes (inert-knob falsifiability).
- Existing guards re-run green: `fortspinnung_reproduction_test.py` (byte
  identity), `fortspinnung_opening_test.py`, `fortspinnung_engine_library_test.py`.

## WCGW (E006)

- **Gate thresholds vs the probe.** The §10 floors (10/5) were calibrated on a
  scratchpad probe; this build re-implements the metric from its definition.
  Mitigation: validate against the mined vocab — the known verdicts (singers
  pass in their home keys; bouncers fail) are asserted in the gate test before
  the thresholds are trusted.
- **Bend alignment missing** (a journey hop the wheel cannot bend to): assert
  at compile time with a message naming the connector escape hatch (L021).
- **Arch inertness**: guarded by the flat-vs-arched bytes test.
- **Golden drift**: no existing code path altered except period.py renames;
  the repro test is the tripwire and runs in the same commit.
