# prelude_planner — frozen interfaces (E001/E002)

> **SUPERSEDED / EXCISED 2026-08-14 (VM migration, #0280).** This planner layer sat above the built
> Fortspinnung engine (`src/figuration/fortspinnung/`), which the VM migration (commit 2bf281de) deleted
> outright — package, both `FortspinnungModel` classes, and `render_period`/the S1 repro. The prelude
> now composes on `device_schedule` + the VM, not this parallel path. Kept as design record; all
> `src/figuration/fortspinnung/` references below are to deleted code. The file stays at this path
> because other documents link to it; moving it to `docs/archive/` is left to the orchestrator.

Status: interfaces frozen 2026-07-03. Implements
`Tier3_Design/prelude_planner_design.md` (removed from the tree; its last version is in git history
at `6d27e2b82`)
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
    intensity: str         # the second voice's density (follower if trading, bass if static)
    lead_high: bool | None # None = static texture; True/False = dialogue, that voice leads
    solo: bool             # the lead alone (opening flourish / liquidation tail)
    figure: StepFigure     # the chord's figure realisation (grain/notes/rider)
```

Texture is PER STEP (finding #0120 Tier 1, 2026-07-03): the planner compiles
who leads every chord and each chord's second-voice density; the executor only
dispatches. A dialogue leg's swap schedule is LEG-LOCAL (each dialogue section
opens with the high voice's statement), and `solo` may mark a liquidation tail
at a leg's end, no longer only the opening prefix. The FIGURE is per step too
(#0120 Cause 3, same day): each chord carries its own `StepFigure`
(slot_figure.py), and the chord's span follows it (`figure_span` /
`prelude.step_spans` — the harmonic rhythm broadens with an augmented figure).
`LegTexture` gained `figure` (the leg's realisation) and `accel_to` (a second
figure from the leg midpoint — the acceleration drive); slot figures are
static-texture only.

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

### textures.py — per-section texture (finding #0120 Tier 1)
- `LegTexture(frozen)`: `intensity: str`, `chords_per_lead: int | None = None`,
  `solo_tail: int = 0` — one journey leg's voice relationship. `chords_per_lead`
  set = the carrier-swap dialogue at that LEG-LOCAL cadence (`intensity` is the
  follower's density, `held`/`sparse` only — the operator's never-broken
  ruling); None = the static texture (`intensity` is the bass density,
  `STATIC_INTENSITIES` = held/sparse/broken — `running` excluded, the rejected
  lockstep). `solo_tail` strips the leg's last N chords to the lead alone (the
  liquidation). Validation in `__post_init__` (throws on an illegal pair).
- `leg_marks(tx, leg_len) -> list[StepMark]` — one leg's per-step
  `(intensity, lead_high, solo, figure, suspend)` marks; the swap phase
  restarts at the leg. `LegTexture.settle_to` (2026-07-03) eases the
  intensity to a second value at the leg midpoint — the graceful wind-down
  (the lock pulses then settles to the dyad), the mirror of `accel_to`.
  `LegTexture.suspend` (#0121 Engine 3, 2026-07-03; dyad floors only) marks
  the SUSPENSION CHAIN: alternating "anchor"/"hold" roles per step (never
  the leg's last step — the bend); a HOLD step's chord gains the `seventh`
  flag at compile (plan.py), so the held inner tone is the new chord's
  PREPARED seventh (3rd of chord j == 7th of chord j+1 on any
  descending-fifths pair, degree arithmetic), sounding a 7th over the root
  and resolving down by step to the next anchor's third — chained sevenths
  (Corelli/846), R015-clean by construction. The chain is OPPORTUNISTIC:
  the drone ledger and the bass-octave window outrank it (`voicing.py`
  `_inner_tone`); a geometrically impossible hold re-anchors, never fakes.
  `voice_spreads` also gained per-chord ``floors``
  (`arch_anchor(i) - ladder_half`, supplied by the executor) — the EXACT
  no-crossing ceiling replacing the worst-case global cap.
- `step_marks(*, lens, lock_start, chords_per_lead, textures, solo_chords)` —
  every step's mark. `textures` None = the UNIFORM path (one texture everywhere
  from `chords_per_lead`, its intensity shaped by the §4g half-sine arch —
  the short planner batch); a map = one LegTexture per journey leg plus the
  lock (lengths asserted), per-leg constant intensity (the map IS the arch).

### plan.py — the compiler (§4d-g)
- `PlanStep` (above).
- `compile_prelude(*, journey, engine, lock, repeats, final_repeats,
  solo_chords, chords_per_lead, lock_key, textures) -> tuple[PlanStep, ...]`
  (2026-07-03: `dialogue: bool` replaced by `chords_per_lead: int | None` —
  the compiler now owns the swap schedule; `textures` added):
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
  - the per-step texture marks come from `textures.step_marks`: with no map,
    the §4g arch — a half-sine over the texture's ladder (dialogue
    `("held", "sparse")`, static `("held", "sparse", "broken")`) peaking at the
    lock's first step and falling to `held` across it — with `solo` the
    opening prefix; with a map, per-leg textures as above (`solo` = the
    opening prefix plus any leg's `solo_tail`).
- `compile_connector(*, name, from_key: Key, count) -> tuple[PlanStep, ...]` —
  a connector (engines.yaml `connectors`) is a V7->I cell replicated across
  keys stepping by `semitones` per repetition (Monte +2, Fonte -2), expressed
  as PlanSteps in each visited key. For hops the wheel cannot bend to (§4d).

### slot_figure.py — the metric-slot figure rider (#0120 Cause 3, first slice)
- `StepFigure(frozen)`: `grain` (1/16 | 1/8 — augmentation/diminution),
  `notes` (head-note count, None = full), `slots` (rider choice), `moves`
  (an optional CONTOUR-FAMILY pattern replacing the head's own moves; the
  first family is the 846 straight-up arpeggio `(20, 20, 20)` — cells that
  sweep their own chord, so adjacent cells follow the harmony; the head's
  own short arc re-seated identically read as a stuck turn, operator
  "nonsense" verdict 2026-07-03). `CLASSIC` = the shipped running-16th
  full-head chord-ladder walk, byte-identical; a truncated or slowed figure
  must set `slots=True`.
- `figure_span(fig, head)` — the chord's whole-note span under its figure:
  the HARMONIC RHYTHM follows the figure (grammar axis 2); an augmented
  chord lasts longer.
- `ride_slots(head, *, key_pc, mode, pcs, anchor, reg, fig)` — the head on
  the DIATONIC ladder with interval MAGNITUDE respected (|raw|/10 scale
  steps: a mined third travels two where a step travels one — the
  un-collapse of the ±2-rung law); STRONG slots (even note indices) and the
  final note land chord tones in the move's own direction; a WEAK slot may
  carry a non-chord tone only as an isolated stepwise passing/neighbour
  (step in, step out onto a chord tone — R015-safe by construction; chained
  scale runs want the seventh-chord vocabulary, future work). FREE fixity
  (re-seats per chord); static textures only — the dialogue answer machinery
  rides the classic surface (asserted). Contour families / NCT policies /
  the DUAL fixity switch beyond this slice remain the figure-model roadmap.

### bass_engines.py — accompaniment engines (finding #0121, Engines 1-2)
- `MODES = ("walking", "pulse", "ornament")` — the low-voice palette beyond
  the in-place broken chord; `render_accompaniment(...)` dispatches to the
  classic `render_bass` for every other intensity (byte-identical) and
  returns `(events, walk_end)`.
- **walking**: a directed continuo line — 4 notes/chord on the diatonic bass
  ladder capped strictly below the figure's floor (the register law shared
  with the voicing spine and the pedal rock); greedy moves of at most two
  rungs, a two-rung move only onto a chord tone (consonant skip; single
  steps may pass through NCTs — R015 by construction); the last note forced
  onto a chord tone; every choice D013-vetoed against the lead sampled one
  sixteenth before each attack (`answer.lead_sampler`, promoted public);
  continuity threaded (`PeriodThreads.prev_walk`); each chord aims at the
  NEXT PlanStep's pin-or-root (`prelude._bass_pc_of` lookahead; own root on
  the final chord). Measured gait ~60% seconds, rest consonant skips (926).
- **pulse**: the pedal pitch re-struck 3x per chord (drum bass); composes
  with the pedal-octave rock and the voiced dyad.
- **ornament**: a written lower mordent (main, `scale.step_below`, main)
  then a sustain (926's resting-voice living drone); composes with the dyad.
- `textures.STATIC_INTENSITIES` = the density trio + `MODES` (the uniform
  arch ladder stays the trio). Residual: seat-seam parallels are the shared
  un-vetoed class — finding #0122.

### voicing.py — the chord-voicing spine (grammar Step 0 / R1)
- `Spread(NamedTuple)`: `p0 < p1 < p2 < p3 < p4` — one chord's voiced 5-pitch
  spread. `p0` = the pinned-or-root pitch class in the held-bass register
  (exactly the S1 held pitch — byte-compatible); `p1` = the STRUCTURAL inner
  tone, strictly below the running figure's floor
  (`soprano_anchor - ladder_half`, the same register law that directs the
  pedal rock); `p2..p4` = the compact chord-tone stack above `p1` — the
  Tier-2 figure model's declared tone supply, computed and tested but not yet
  sounded.
- `voice_spreads(*, chords, reg, spans) -> tuple[Spread, ...]` — pure,
  voice-led left to right: `p1` is the chord tone nearest its predecessor
  (ties downward; seeded at `bass_anchor`), which on the descending-fifths
  wheel yields the common-tone-or-step walking line of grammar R1 ("p1 walks
  by step"). Threads through UNSOUNDED chords too, so every re-entry of the
  voiced floor is voice-led. ``spans`` (each chord's duration) puts the
  HARPSICHORD DRONE RULE on the whole floor: the inner-tone choice keeps a
  contiguity ledger of the floor's sounded pitches (bass and inner tone,
  backward and one chord forward) and steps to the nearest DIFFERENT chord
  tone rather than let any pitch chain to a full bar — at augmented spans a
  common tone across two chords is already a bar. Throws when no chord tone
  fits between the bass and the figure floor (L021, names the register fix).
- Consumption today: `bass.render_bass(spread=...)` deepens the HELD floor
  into the 846 sustained dyad `(p0, p1)` — p0 keeps the pedal-octave
  oscillation; the inner tone is omitted on any chord where the lifted pedal
  would reach it (the pedal never leaps over its own inner line). Sparse /
  broken / dialogue / the figure are untouched. Cross-bar suspensions remain
  a later consumer (grammar R2; escalation: the Tier-2 figure model).

### prelude.py — the executor (deterministic, A005)
- `render_prelude(*, plan, head, reg, base, voiced=False) ->
  tuple[list[PeriodEvent], Fraction]` — one loop over `plan` calling
  `period.render_chord` (the existing per-chord renderer, made public) with
  each step's key/mode/intensity/`lead_high`/`solo` (2026-07-03:
  `chords_per_lead` removed — every texture decision arrives compiled inside
  the plan); then `period.close_pac` (DELETED code with the rest of this
  layer -- no `close_pac` exists in `src/`, so it composes no same-voice chord
  today; notation_output.md S3.10 lists the live producers) in the final key — the held tonic with
  the SOPRANO ON THE TONIC pc (a true perfect arrival; `close_tonic`'s
  nearest-anchor rung may land on the fifth and stays as the S1-golden
  placeholder). Threads `PeriodThreads` across the whole stream; register
  arch spans the full plan (`steps=len(plan)`). `voiced` (2026-07-03, the
  Step-0 spine; default False byte-identical) computes `voice_spreads` over
  the whole plan via `period.step_chord` and hands each chord its spread.
  Each step renders under ITS OWN span (`step_spans(plan, head)`, public —
  the one clock the executor and any window-based analysis share) and its
  own `figure` handed to `render_chord` (2026-07-03, Tier-2 slice).
- `boundary_reset(st)` — at every texture-kind flip (static <-> dialogue) the
  executor clears the dialogue's threaded memory (`prev_foll`/`prev_lead`/
  `prev_high`): a dialogue section never voice-leads from notes heard under a
  different texture. The low-register seat and pedal-octave state survive
  (they belong to the register, not the dialogue).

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
  final_repeats=2, solo_chords=3, textures=None, voiced=True) -> (events,
  plan, head, end)` — compiles the tour with `lock_key=home` so home is
  tonicised only at the PAC; interior legs spin `repeats`, the dominant
  approach `final_repeats`. `voiced` (2026-07-03, the Step-0 spine, ON by
  default here — the production composer is where the depth is exposed and
  ear-gated) deepens the held floors into the 846 dyad; False = the bare
  pre-spine floors.
  The "no cadence but the PAC" guarantee: the tour ends on the dominant, its
  closing tonic is dropped (ends on V/V), and the lock (V7 of home over the
  dominant pedal) makes the one arrival -- there is no interior V-I onto home.
  `textures` (2026-07-03, replaces `chords_per_lead`) defaults to the
  operator-approved `_TOUR_TEXTURES` map — one LegTexture per tour leg plus
  the lock: **conversation** (invention dialogue, swap every 4, held answers)
  -> **stillness** (static held: the lead over long low notes) -> **quicker
  conversation** (dialogue, swap every 3, sparse answers) -> **drive** (static
  broken: arpeggiated support, no swaps) -> **dissolution** (the lock as a
  static held dominant pedal, octave-rocked; its final V7 `solo_tail=1`, the
  running line utterly alone before the PAC). A custom `journey` needs a map
  of matching length. Every leg is CLASSIC — the 1/16 grid (operator ruling
  2026-07-03: augmented 8th-note figures, auditioned as stillness arpeggios
  and a drive acceleration, are "not bach, not baroque" and were REMOVED;
  cf. the fantasia 1/16-grid ruling). The slot machinery stays available,
  unwired in production. The #0121 engine map (2026-07-03, ear-gate
  pending): the stillness leg's floor is the ORNAMENTED pedal, the drive
  leg's a WALKING bass, the lock a PULSING pedal (+ solo tail) — the low
  voice's palette varies per section while the lead stays on the 16th grid.
- CLI: `tools/prelude_audition.py --mode full --home C --notes 7 --repeats 3`
  (full mode ignores --chords-per-lead/--bass/--follower: the map owns the
  textures).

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
    # NINE steps -- four V7 <-> I6/4 rocks ending on V7 (~3.9 bars at the
    # 7-note span). The original five (~2.2 bars) prepared the cadence too
    # swiftly (operator ear-ruling 2026-07-03: "it would merit 3-4 bars to
    # wind down to the close more gracefully"). The map stages the wind-down
    # with LegTexture.settle_to: pulse for the first half, the sustained
    # dyad for the second, the final V7 lead-alone.
    - {chord: 5, bass: 5, seventh: true}   # x4 pairs, then the closing V7
    - {chord: 1, bass: 5}
    # ... (see engines.yaml for the full nine)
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

2026-07-03 (#0120 Tier 1): `render_chord` now takes `lead_high: bool | None`
and `solo: bool` instead of `chords_per_lead`/`solo_chords` — the swap
schedule and solo policy are the CALLER's (piece-global in `render_period`,
which computes them at its call site byte-identically; compiled per step in
the planner).

2026-07-03 (Step-0 spine): `step_chord(step, *, key_pc, mode) -> (pcs, root,
pin)` extracted as the ONE step-to-chord derivation (render_chord and the
executor's spread builder share it, A007); `render_chord` and `_static_chord`
thread an optional `spread` down to `render_bass` (default None —
byte-identical; `render_period` never passes one, so the S1/S2 paths are
untouched by construction).

2026-07-03 (Tier-2 slice): `render_chord` gains `fig: StepFigure = CLASSIC`
and picks the lead's rider in its static branch (`ride_slots` vs the moved-up
`ride_figure` call — identical arguments, byte-identical); `_static_chord`
now receives the lead line `(mids, durs)` instead of riding it itself.
Dialogue chords assert the classic figure (slot figures are static-only).
The pedal-oscillation rule moved to `bass.pedal_octave` (M008: period.py hit
the 80-SLOC cap; the drone rule lives with the held bass that obeys it).

`bass.pedal_octave`'s rock direction is GEOMETRIC: the figure's
ladder is centred at `arch_anchor >= soprano_anchor` (the arch only raises),
so the figure never sounds below `soprano_anchor - ladder_half`; the pedal
rocks UP exactly when its upper octave stays strictly below that floor, else
DOWN. This closes both failure modes found in sequence: the original
unconditional +12 could cross above the figure's dives (L004, surfaced by the
liquidated lock — the gate selects wide-walking heads, so deep dives are the
norm), and an unconditional -12 reached subcontra pitches (D1 for a G home)
the operator ruled "silly" (2026-07-03). Concretely: D pedal 38<->50 (up),
G pedal 43<->31 (down — 846's own low G). Only same-pc pedal runs are
affected (`pedal_point`, the lock); the S1 golden and the moving-bass engines
are byte-identical.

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
- `prelude_texture_test.py` (#0120 Tier 1) — technical: the map compiles
  per-leg kinds/intensities, the swap phase is LEG-LOCAL (fixture: leg 2's
  opening chord leads HIGH where a piece-global schedule would hand it low),
  `boundary_reset` clears exactly the dialogue memory; negative technical
  REJECT FIXTURES: broken follower, running static bass, whole-leg solo tail,
  mis-sized map, map + global `chords_per_lead`; musical: the full prelude's
  sections show >= 4 distinct low-voice densities, the lock's pedal is ONE
  pitch class rocked over two octaves, the last doorstep chord is lead-alone;
  negative musical: the UNIFORM map (#0120's cookie-cutter) is strictly
  out-varied.
- `prelude_figure_test.py` (the slot rider) — technical: strong slots and
  final notes land chord tones, the admitted NCT is a stepwise isolated
  passing/neighbour; MAGNITUDE falsified against the collapse (a third and
  a step render identically under the classic rider, differently under the
  slot rider); the 846 arpeggio family sweeps its own chord; grain sets the
  span and the spans tile the piece exactly; negative technical REJECT
  FIXTURES: off-grid grain, 1-note figure, slowed CLASSIC, mis-sized
  contour pattern, slot figure on a dialogue leg; musical: the PRODUCTION
  map stays on the 1/16 grid on every leg (the operator ruling) while a
  custom slot map still compiles (machinery alive, unwired).
- `prelude_voicing_test.py` (Step-0 spine) — technical: spreads are
  ascending chord-member stacks, p0 on the pinned/root bass pitch, p1
  strictly under the figure floor, deterministic; the p1 line walks the wheel
  by common tone or near-step; negative technical REJECT FIXTURE: a register
  whose figure floor meets the bass throws naming the fix; musical: the
  voiced full prelude's held floors are true dyads with a MOVING inner line,
  and the knob is not inert (voiced vs bare bytes differ); negative musical:
  on the voiced render no voice crossing on the 16th grid, the inner tone is
  never leapt over by the lifted pedal, and no pitch sounds contiguously for
  a bar (the drone rule survives the dyad).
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
