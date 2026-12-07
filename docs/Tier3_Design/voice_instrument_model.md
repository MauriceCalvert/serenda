# The voice / instrument model — Form × Texture × Instrumentation × Idiom

> **Status (2026-12-07): a historical record of the v1.7 voice/instrument
> factoring, superseded.** The genre model is now `Tier1_Normative/axes.md`
> (about 20 axes in five dimensions: rhetoric, metre, tonality, counterpoint,
> surface); the voice -> instrument binding is the formation and consort data
> (`data/formations/`, `data/consorts/`; design in `nvoice_parts.md`). The
> `instrumentation:` genre key was deleted at parts-core K12. The four-axis
> formula below is kept as the v1.7 record.

Status (v1.7, historical): NORMATIVE for the v1.7 cycle. Authored 2026-06-23 (Phase 1
deliverable, written when its absence was found in Phase 2). This is the
canonical decomposition the genre-pluralism charter named; every texture
and instrumentation decision in v1.7 is expressed in these terms.

## 1. Why this doc exists

"Voice/instrument interaction" reads as one thing and is four. Before
v1.7 the engine only ever realised **two harpsichord voices**, so the
four axes were collapsed into a single hard-wired path and the questions
they each answer were never separated. v1.7 lifts the engine off that
duet, so the factoring has to be made explicit and load-bearing. This is
that factoring.

```
GENRE = a point in ( Form × Texture × Instrumentation × Idiom )

  Form     composition_model   — the spine grammar + the lead-rotation schedule
  Texture  voice_count + simultaneity — how many lines, how they align in time
  Instrumentation   instrumentation     — what timbre carries each line, and whether it moves
  Idiom    national style      — ornament/diminution dialect (untouched this cycle)
```

The axes are **orthogonal in intent** — you can change how many voices
sound without changing what plays them, change the timbre without
changing the counterpoint — but they are **not orthogonal in
realizability**: a single keyboard couples Texture to Instrumentation through
physical playability (§5). That one coupling is the only place the axes
touch, and it is deliberately the one genuinely new seam v1.7 builds.

## 2. What each axis owns

### Form — the line logic (`composition_model`)

Form owns the **spine** (the grammar that lays out exposition,
episodes, cadences — the registry-dispatched `composition_model`) and
the **lead-rotation schedule**: which voice is melodically primary, and
where primacy hands off. The lead schedule is the *only* part of "taking
turns" that is compositional — it is drawn in the planner (A005) and
replayed in the executor, `phrase_index`-driven (D009). Today it is
implicit in `entry_planner`'s alternation; v1.7 Phase 4 lifts it to a
first-class `LeadSchedule`. *(Corrected 2026-12-07: `LeadSchedule` now exists,
`src/common/domain_lead.py`.)*

### Texture — the temporal alignment of lines

Texture owns how many lines sound and **how they align in time**,
expressed on the merged attack grid (#0057):

- **`voice_count`** — how many lines.
- **`simultaneity ∈ {independent, mixed, chordal}`** — the demoted-
  homophony knob. `independent` is rhythmically free counterpoint
  (today's only case); `chordal` is voices attacking together as
  intervals over a bass; `mixed` interleaves.
- **the max-coincident-attacks rule** — *at most `voice_count − 1`
  voices may share an attack offset*. The "never all attack together"
  constraint: even chordal texture keeps one voice off the shared
  attack so the grid never reads as a block. Enforced at generation
  (D010 *prevent*) with a checker common-offset guard (D013) as the
  falsifiable detector. *(Corrected 2026-12-07: retired for keyboard
  textures, R11; `prelude_voices.md` §4.11.)*

Texture also sets **the bass's role** — and this is the load-bearing
distinction:

- In **imitative** texture the bass is a *true voice*: it states the
  subject, it contends as a co-equal contrapuntal line.
- In **figural / chordal** texture the bass is a *continuo bass*:
  foundational, harmonically determined, **not** a co-equal contender.

This is the load-bearing exception to OD-1 (§4): the joint solve runs
over co-equal *contenders*, and a continuo bass is not one. It is
already latent in the models — a figuration span names its figure's part
(`FigurationSpec.lead_part`), and the other supports the bass; and
variation/ground fixes the bass as the given substrate.

### Instrumentation — the timbre carriage

Instrumentation owns *what timbre carries each line*: the declarative consort
(`data/consorts/`, bound to a formation; the former `instrumentation:` list is refused
since K1 of the parts core), and the **binding** voice → instrument (§3). On a consort each
voice rides one monophonic instrument; on a keyboard two voices (hands)
ride one polyphonic instrument. Instrumentation reaches every instrument through
the model (A006), in concert pitch, from `data/instruments/*.yaml`
(A003 — instruments are data); no instrument assumption is hard-coded in
a generator.

### Idiom — the national style

Ornament / diminution dialect (Italian vs French vs galant). **Untouched
this cycle.** Named here only to keep the factoring complete.

## 3. The binding object (the `static` case)

The binding is the data object that connects Instrumentation to the voices.
Today it is `Scoring.assignments: dict[int, Instrument]` — a **constant**
map, voice → instrument. This is the `static` binding, and it is the
only binding v1.7 ships.

```
static    Scoring.assignments  — a constant dict[voice -> Instrument]   (v1.7)
schedule  list[(bar_span, dict)] — time-varying binding                 (deferred, OD-2)
```

The `schedule` binding (a voice changing instrument mid-piece — the
concertante case) is gated behind **OD-2** and out of scope until the
operator rules whether re-orchestration is composition or performance.
Until then the binding is `static`.

The consort (`consort: <name>` in the genre YAML) is the authoring surface for
the static binding: it names a formation (`data/formations/<name>.yaml`) and one
row per part, voice `i` riding row `i`'s instrument stem (and, on a keyboard, its
`actuator:`). The loader hands the planner a `FormationBinding`, which
`driver_scoring.scoring_from_formation` turns into `Scoring.assignments`. An
instrument with no `data/instruments/<name>.yaml` is an authoring error, caught at
load with a message that names the missing file. A genre naming no consort
composes on the default binding (`data/formations/_defaults.yaml`: the
harpsichord pair, formation `keyboard_2`, the duet). The former `instrumentation:`
list is refused at brief resolution (K1); since K12 a retired knob, refused even null, its
brief field deleted.

> **Superseded at M2 by `consort:`** (render-mix model, RATIFIED 2026-06-26,
> `render_mix_model.md` §4 / `Tier4_Specs/render_mix.md` §2). A genre will name
> `consort: <name>` and a first-class `data/consorts/<name>.yaml` becomes the
> single source of truth for the binding — the same top-to-bottom `instrumentation[i]`
> map, plus the render-time mix (profile / pan / send / duck). The loader splits
> it across the A005 line, handing the planner the `instrument` stems *only*.
> `instrumentation:` remains the description here until M2 lands; the binding map is
> identical, so the migration is byte-identical. *(M2 landed; K1 of the parts core
> refused the key, and the paragraph above now describes the consort.)*

### Physical instrument identity (`Instrument.body`)

Two bindings can name the **same physical instrument** — a keyboard's
right and left hands are two voices on one harpsichord. `Instrument.body`
carries that identity: bindings sharing a `body` are the same physical
instrument. It is the key the playability clamp (§5) groups on, and the
only thing that distinguishes a keyboard's two hands (one body, shared
compass) from a two-instrument consort (two bodies, separate compasses).
The body is the FORMATION's body id (`PartSpec.body`: `keyboard`,
`player_1`), the performer (L004) — never the instrument stem, which
`Instrument.stem` carries — so two copies of one instrument are two bodies
unless the formation seats both parts on one.

## 4. The joint solve and the continuo-bass exception (OD-1)

OD-1 (operator, 2026-06-23) ruled that the destination solver is the
**joint N-voice solve** (approach A), not sequential layering (B). A
solves the **co-equal contenders**, not `voice_count`. Freezing a voice
is only B's sin when the voice is a *peer*; freezing a voice that is
legitimately *prior* is correct. So these stay **frozen context** —
`FrozenNeighbour` input to A, not a free dimension:

- a **continuo bass** (figural / chordal texture),
- a **ground bass** (variation),
- a voice currently **stating the subject** (a fixed entry).

The joint dimension **K is the co-equal count**, which a continuo bass
and any fixed entry both reduce below `voice_count`. The `domainᴷ`
blow-up needs four *simultaneously-free co-equal* voices — which continuo
and subject entries prevent — so this exception is exactly what keeps A
tractable. The measured cost model lives in `v1_7_plan.md` (now `workflow/archive/plans/v1_7_plan.md`) Phase 5 (the
joint-3 tractability spike, 2026-06-23): the production solver is already
a beam search, so joint-K is a coverage/quality question, not a compute
one.

## 5. Instrumentation × Texture couple through playability (#0075)

The axes are orthogonal in intent but not in realizability. A **consort**
dissolves the coupling — one monophonic line per instrument, so any pitch
in the instrument's compass is playable and there is no cross-voice
constraint. A **single keyboard** imposes a *cross-voice physical*
constraint: two hands, a hand-span, staff reconciliation. That coupling
is finding **#0075**, and it is the one genuinely new seam v1.7 builds
(Phase 2b) — a Instrumentation-conditioned veto during the solve.

### The per-voice compass clamp (#0074)

The lightweight slice of playability is the **compass clamp**: each voice
is gated on the range of the instrument actually scored to it.

- Voices on **distinct bodies** (a consort) each clamp to their own
  instrument's effortless compass. A soprano-recorder voice handed a
  bass-register pitch is a `range` fault.
- Voices sharing **one body** (a keyboard's two hands) share that body's
  **union** compass — a hand straying into the other's register is
  performance practice (S001), not a fault. The union is the correct
  *degenerate* case here, not the general rule.

Before #0074 the driver collapsed *every* voice to one piece-wide union
band `[min(sounding_low), max(sounding_high)]` across all assignments.
On a single keyboard that union is correct; the moment voices ride
distinct instruments it is a hole — the band widens to
`[lowest_low, highest_high]` and a soprano-recorder voice handed a
bass-register pitch passes the gate. `Scoring.voice_compass()` closes the
hole: it groups voices by `body`, unions within each body, and gives each
voice its body's compass. The keyboard (one body) is byte-identical to
the old union; the consort (N bodies) gets N tight gates.

### The prevention side (#0079): generators keep each voice on its instrument

`voice_compass()` is the **detect** side (D010). The **prevent** side is
that the generators choose each voice's octave inside the band of the
instrument scored to it — never the consort-wide union — *at the point the
octave is chosen*, voice-agnostically (D011), reaching the instrument
through the scoring model (A006). The exposition (exordium) used to stack
each lower voice one octave below the first (`octave = first - (voice -
first)`), blind to the scored instrument, so a recorder consort wrote
voices a third-to-a-sixth below their floor. Now:

- The **exposition** octave picker / collision dodge price floor and ceiling
  against each voice's own band; voices sharing a body keep the historic
  keyboard frame (the right hand's planning band) and blind stacking, so the
  keyboard is byte-identical, while a consort voice is seated in its own
  instrument's compass.
- The **entry planner** and the **cadence renderer** anchor each line into
  the per-voice planning band via the single-source
  `Scoring.voice_planning_band()` (the planning analogue of `voice_compass()`:
  it groups voices by body and gives each its body's union planning band — the
  keyboard's piece-wide frame, a consort voice's own band; a voice bound to ONE
  keyboard hand for the whole piece plans in that hand's own band instead, #0400,
  its compass still the keyboard's). A line whose stored
  anchor would leave the compass is shifted by whole octaves into it before
  realisation (`render_grids.best_octave_shift_into_compass`) — the contour and
  degrees are preserved (L025), only the register moves. On the wide single-body
  keyboard the shift is always zero.
- The **episode renderer** is capability-first (#0111 Stage 2-3): the register
  is decided ONCE per repetition, *pre*-solve, by `render_grids.seat_voice`
  (the same `best_octave_shift_into_compass` primitive applied to the rep's
  knots), and the solver enumerates only pitch levels inside the seated compass
  (`cap_filter_pls`), so the line is BORN in range (D010) instead of folded into
  it afterward. The old emit-time seat (`_anchor_pos_in_compass`) is gone:
  realisation reads the seated anchor. The directed **free tail** is not a
  repetition and is never seated: it continues the last repetition's line in
  that repetition's seated frame (#0472), its first knot a note already
  sounded, so it reads the playable band in that frame (`capability_pl_bounds`),
  chooses its chord-snapped targets inside it, and asserts both knots lie
  there -- a whole-octave seat would move the sounded start (a keyboard tail
  once seated -1 when its snap overshot F6). The keyboard-era per-seed octave
  correctors (`_octave_shift_if_needed`, `_uncrossed_opening_knots`, since #0144
`_uncrossed_span_knots`) are retained
  for the single-body keyboard (where they are byte-identity-load-bearing and the
  wide compass absorbs them) and skipped for a consort (where the seat authority
  owns register). On the wide single-body keyboard the seat is always zero, so
  the keyboard episode is byte-identical.

The octave choice is always the **least-breach** placement at the diatonic
octave grid. A subject/answer wider than the narrow consort compass would
still poke one semitone past an edge at every integer octave — a generator-side
span conflict, not a register-selection defect. That residue is now prevented
at the source (#0098): the subject generator binds its span budget to the
tightest SCORED voice's compass, **minus an octave of grid slack**, so it never
emits a subject the narrowest voice cannot octave-seat. The budget reached the
instrument through the data (A006: `playability.tightest_voice_compass`
-> `subject_generator.harmony.max_diatonic_span_for_semitones`), and clamped the
generator's three span controls for a consort while leaving the keyboard (one
wide body) byte-identical. *(K1: `tightest_voice_compass` had no production
caller left and was deleted; the subject generator is superseded by the
counterpoint solver, `counterpoint_solver_legal_set.md`.)*

### The full reach model (#0075, low priority)

Past the bare `range`, the instrument schema declares `reach` (string/
fret/span geometry, `combinable` double-stops, `max_position`,
`max_gap`) and `max_simultaneous` (polyphony per actuator). Every one of these now has a **consumer** in
`playability` (the field-by-field map is `Tier2_Architecture/playability.md` §7): the
keyboard two-hands / span check `body_can_hold` (Phase 2b) and the string-reach geometry
(`multistop_reachable` — `combinable` / `max_position` / `finger_reach` /
`max_gap` decide double-stop reachability). (The per-actuator physical
leap ceiling was excised — operator ruling 2026-08-31; leaps are bounded
only by the stylistic `max_leap_semitones` at generation.) They remain **inert in the live engine** until a polyphonic
instrument emits a chord — the engine writes one monophonic line per
voice, so there is nothing to fire on today — but each ships with a
falsifiable fixture it must reject, and the directory is schema-validated
on every test run. See `playability.md` §7, §10 for the implementation
status.

## 6. The cycle taxonomy (no new `composition_model`)

The textures v1.7 reaches all map onto the four axes with **no new Form
model** — they are Texture/Instrumentation points over the existing spines:

| case | voice_count | simultaneity | instrumentation | binding | phase |
|---|---|---|---|---|---|
| consort, rotating lead | N | independent | N mono instruments | static | 1 |
| keyboard chords over bass | N | chordal | 1 keyboard | static | 3 |
| >N instruments, rotating | N | any | M > N | **schedule** | deferred (OD-2) |

## 7. Where it lives (code map)

- `common/domain.py` — `Instrument` (with `body`, `stem`, `planning_body`), `Scoring`
  (`assignments`, `formation`, `voice_compass()`; `preferences` was deleted at the parts core's K12).
- `common/domain_formation_binding.py` — `FormationBinding` (the formation plus one
  `PartBinding(part, instrument, actuators)` per part); `common/formation_binding.py` —
  `load_default_binding` (the no-consort duet); `mix/consort.py` — `load_consort_binding`.
- `driver_scoring.py` — `scoring_from_formation()`, the one scoring builder (A003);
  `driver_capability.py` — `part_instrument()`, one part's Instrument;
  `driver_resolve.py` — `_resolve_scoring()` (consort or default binding).
- `data/instruments/*.yaml` — the instrument library (A003); see
  `playability.md` for the schema.
- `checker/piece_checker.py` — `_check_ranges` consumes the per-voice
  `voice_ranges` the driver derives from `voice_compass()`.

## 8. Laws touched

- **A003** — instruments and the consort / formation binding are data (YAML).
- **A005** — the lead schedule is drawn in the planner, replayed in the
  executor; the binding is `static` (constant) for the engraved layer.
- **A006** — every axis reaches the instrument through the model, in
  concert pitch; no instrument assumption hard-coded in a generator.
- **D009** — the lead schedule is `phrase_index`-driven.
- **D010 / D013** — the max-coincident-attacks rule prevents at
  generation and detects at a checker common-offset guard.
- **D011** — generation is voice-agnostic; a voice is its role and its
  pair, not its register name.
- **OD-1** — approach A solves the co-equal contenders; the continuo
  bass, the ground, and a subject entry are frozen context (§4).
