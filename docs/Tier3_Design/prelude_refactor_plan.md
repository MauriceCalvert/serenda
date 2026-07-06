# Prelude engine refactor — critique-shaped, for genres and variety

Status: **partially implemented, 2026-07-04** (branch `s/prelude-refactor`).
Grounded against the current tree (`src/figuration/fortspinnung/`,
`src/composition_model/`, `src/driver.py`) and adversarially stress-tested.
Builds on
[`prelude_planner_design.md`](prelude_planner_design.md),
[`bach_prelude_grammar.md`](bach_prelude_grammar.md), and the predictability
critique (findings [0121](../../workflow/findings/0121-fortspinnung-accompaniment-engines-walking-pulse-suspension.md),
[0123](../../workflow/findings/0123-fortspinnung-interior-spin-verbatim-laps.md),
[0124](../../workflow/findings/0124-preludes-bypass-compose-no-perf-no-engraving.md)).

## Implementation status (2026-07-04)

| plan item | status |
|-----------|--------|
| **1a.3 recipe -> data** (engine/register/tours/textures -> `forms.yaml`, defaults byte-identical, falsifiable validator) | **DONE** (`forms.py`, `forms.yaml`, `fortspinnung_forms_test.py`; the `grand` form reproduces the old constants byte-for-byte) |
| **1a §9.2 arch-monotonicity invariant** (explicit + tested + falsifiable) | **DONE** (`prelude_arch_test.py`) |
| **1b fix B directed climax** (re-point the register arch to the dominant leg) | **DONE, register trajectory only** (`arch_anchor` gains an opt-in peak/plateau; climbs to the doorstep, dissolves to base across the lock; only-raising so no suspension re-validation forced). **Deferred:** the intensity-arc re-arm, and *widening* the span (amplitude stays +-4, so the climax is subtle — its clearest effect is the lock settling low). |
| **Phase 2 root (ii) magnitude rider** (wire `ride_slots`) | **DONE + ear-tuned.** Wired in the `evolved` form (static legs; dialogue legs keep the classic surface; `grand` stays pristine for A/B). Added a `gain` knob to `StepFigure`/`ride_slots` (default 1 = faithful magnitude, byte-identical) after the operator heard gain 1 as "too small, squashes everything"; **gain 2 is the operator's clear win** (wide enough to read, step-vs-leap ratio preserved). |
| **Phase 2 root (ii) — the Kopfmotiv fix ([0125](../../workflow/findings/0125-stepwise-head-space-contradicts-kopfmotiv.md))** (leaping head vocabulary + gate under the magnitude rider) | **DONE, ear-gate pending.** The rider only reveals character on *leaping* heads, but the generated space was all-stepwise (built for the classic collapse). `head_space.enumerate_heads(leaps=True)` adds third/fifth/seventh leaps (`_LEAP_MOVES`, the operator's step/3rd/5th/7th set). The gate judges a candidate the way EVERY leg renders it: `PreludeForm.head_riders()` derives the distinct riders from the legs, and `gated_head` requires the head to SING (full gate) under the widest rider and merely MOVE (`head_gate.moves()` — turns + no-restrike, narrow OK) under each narrower one. So `grand` (one classic rider) is **byte-identical**; `leap_slots` (all-static, one slot rider) is legible throughout; `evolved` (mixed) reads as a Kopfmotiv on the wide legs yet still moves on the narrow dialogue legs. Two ear-fixes landed mid-audition: the mixed form now **opens expanded** (a held-pedal slot leg first) and the both-rider gate stops the dialogue legs collapsing to a one-pitch tremolo (`kopf_leap_mixed_G` no longer opens G×6). Side-effect found + filed: walking bass leaves the harmonic-minor ladder (#0126). **Open:** `gated_head` maximises reach, so winners share a big-leap-oscillation family (Goodhart — the score is a floor, not a target); refining the selection toward contour *variety* is the follow-up if the ear finds them samey. |
| **§10 open questions** | Settled: (2) shared loops inert — yes (build_sections returns empty episodes + zero shared cadences; the tour's own close is the single PAC); (3) keep `figure_span` upward dep, document A009; (4) keep `head_outline`, document A009; (5) unbendable legs — compile-time throw; (6) climax — only-raising trajectory (no re-validation). **(1) modulating HarmonicGrid — BUILT** (`fortspinnung_grid.py`, one `HarmonicSlot` per PlanStep, chord pcs from `step_chord` so the warrant matches the sounded harmony). |
| **1a.1 registry wrapper** (`FortspinnungModel`, modulating HarmonicGrid, PeriodEvent->Note) | **DONE (2-voice, byte-identical), 2026-07-05.** `FortspinnungModel` behind the new `fortspinnung` genre wraps the tower through `compose()` — **finding 0124 delivered**: dynamics + `.note` engraving + `.human.mid` humanisation. The tower is edited **zero**; all glue is `composition_model/fortspinnung_{plan,sections,grid,render,model}.py` + `data/genres/fortspinnung.genre.yaml` + two registry entries + `src/fortspinnung_compose.py` / `tools/fortspinnung_audition.py`. Tower goldens stay green (41 passed). `render_body` emits the tower's exact events as Notes — **byte-identical composed pitches**, pinned by `fortspinnung_model_test` against `compose_full_prelude`. Modulating grid = one slot/PlanStep (+ a padded close slot); the per-event **degree** is derived from the slot's local key. `plan_spine` returns **zero** shared cadences via a fortspinnung coverage invariant (falsifiable: a gap raises). The emergent length is reconciled by pre-computing `total_bars`. **Scope:** wraps `voiced=False` (strict 2-voice); the `voiced=True` sustained dyad is a latent 3rd voice the shared monophonic-voice checker (D008) rejects — deferred as **[finding 0128](../../workflow/findings/0128-fortspinnung-voiced-dyad-is-a-third-voice.md)** (operator's ear-call: 2-voice-clean vs 3-voice). |
| **1a.2 PeriodThreads per-concern bundles** | **DONE (byte-identical), 2026-07-06.** The flat `PeriodThreads` scratch is split into per-concern bundles in a new `period_threads.py` (`DialogueThread` / `LeadThread` / `LowThread` / `PedalThread` / `WalkThread`), each owning its reset. Thread-ownership is now the contract: `PeriodThreads.texture_boundary()` (a static↔dialogue seam clears the dialogue answer only) and `carrier_swap()` (a swap restarts the answer + the lead's figure seat) replace the two-file hardcoded `boundary_reset`, so a new accompaniment engine with cross-chord memory adds a bundle and declares its seam policy in ONE place. The keep/clear partition is preserved exactly (the `s1_low.mid` golden + `fortspinnung_model` composed-pitch pins + the `voiced=False` pins stay green; two new falsifiable bundle tests in `prelude_texture_test` pin the boundary/swap partitions). **Note:** the §5 sketch named 4 bundles; the fifth (`LeadThread`, the figure seat) is a real distinct concern the sketch folded silently — it survives a boundary but restarts on a swap. **Unblocking:** the `period.py` M008 debt (#0127) that §12 flagged as gating the *canonical* fuller fix A (threading `bass_drop` through `render_chord`) was already resolved by the M008 sweep (@2691048, ancestor of this branch); with 1a.2 the bass-engine memory now has a home, so the fuller fix A no longer needs the executor-level sidestep. |
| **root (i) per-leg engine + tour variety** (+ legality validator) | **WIRED + VALIDATED (2026-07-05), ear-gate pending.** The half-plumbed knob (forms.yaml per-leg `engine:` → `PreludeForm.leg_engines`, parsed but unread) now reaches the compiler: `compile_prelude(leg_engines=…)` gives each journey leg its own motor; the head-gate judges each key **under the engine its leg actually rides** (score = render, the #0125 principle; uniform forms reduce to the old key-only gate). §9.1 legality ships as `forms_legality.py` at the parse seam with rejecting fixtures (`prelude_leg_engine_test`): per-hop bend-root existence (the exact per-repeats alignment stays `plan._leg`'s), final-leg closes-on-1, and a data-level **spinning/cadential classification** (`engines.yaml spinning:`) — a cadential oscillator (pedal_point, imitation_restate) is legal **only as the opening leg** (the BWV 775 establishment device), asserted at parse AND compile. **Deviation from the §9.1 letter:** the specced "no interior dominant→tonic step in the leg's own key" checker would reject the shipped wheel itself (descending_fifths interiors pass 5→1 mid-spin at every elided seam; the step engine's frame ends V–I) — the delivered invariant is positional (cadential engines opening-only; the bend truncation already guarantees no interior leg *ends* on a self-key V–I). The **tour shape/length** knob was already data (1a.3 tours). A/B candidate for the ear: `concert_step` (= `concert` with the supertonic-minor leg riding `descending_step`, the BWV 779 rosalia under its sparse dialogue — chord roots stepping down, pinned walking bass, `follow` cell transposition). **Ear verdict 2026-07-05: "all 3 are nice, i can't say X is better than Y" — no preference, so `concert_step` is kept ALONGSIDE `concert` as an equal-quality approved recipe rather than replacing it; the per-leg motor is validated as an architecture-reaching variety axis. Disposition (operator, same day): the genre's SEED picks the form (`fortspinnung_plan.PRELUDE_FORMS`, `seed % 2` — even = concert, so the approved seed-42 renders are unchanged; odd = concert_step), making seed variety reach the harmonic gait.** |
| **fix A structural bass + pedals** | **DOMINANT-PEDAL SLICE DONE (mixed form), ear-approved.** The doorstep lock already pinned `bass:5` (the 846 dominant pedal); the build turns it into the 846 *climax*: a form-level `pedal:` knob (`forms.py`, `_lengthen_pedal`) stretches it to N V7↔I6/4 swings, the lock leg holds a sustained low pedal, and a **register ramp** (`prelude.pedal_ramp_anchor`, `_PEDAL_BUILD_RISE`) climbs the soprano over the held low bass — the rising upper voices, which also de-loop what a static long pedal would repeat (the repetition gate). Form-specific: `grand`/`leap_slots` byte-untouched. **Interior widening-bass v1 BUILT + ear-approved 2026-07-05 ("subtle, but yes, the bass widens"), see §12:** the interior bass transfers down an octave across the climax build (`arch.bass_widen_drop`, `prelude._widen_bass`, range-clamped), widening the span toward the dominant. Executor-level (sidesteps the `period.py` M008 debt + the pedal-rock coupling), `bass_climax` default-off = byte-identical, enabled by the `fortspinnung` genre wrapper. **Remaining:** the descent is modest (the `low` register is boxed — a bolder widening wants a wider register profile or the soprano arch amplitude), multi-bar interior pedals, and the fuller per-step register trajectory. |
| **fix D cadence flourish** | **DONE (mixed form), ear-approved.** `period.cadential_close` breaks the perpetual figure into a block-chord ta-da-DAAH (cadential six-four → V7 with leading tone → a FULL, whole-note tonic spread where the pedal bass resolves 5→1), grounded in the BWV 939/846 close; replaces the bare two-note `close_pac` after a pedal build. Bundled with the pedal (`cadence=recipe.pedal is not None`), so `grand` keeps the plain close. |
| **fix C applied-dominant / E per-lap variety** | **DONE (2026-07-05), ear-approved.** fix C (S13): each interior ii->V chromaticised to V7/V via a length-preserving `_BEND` re-key (`plan._weave_applied`, `applied` knob) -- locally diatonic, warranted, no `period.py`/`scale.py` touch. fix E: the dominant/climax leg was a static verbatim walking spin (the bars-16-19 repetition, #0123); the `concert` form turns it into a TIGHTENING carrier-swap (sparse dialogue) + shortens it (`final_repeats=1`). The carrier-swap itself now ACCELERATES + jitters (`textures._swap_leads`, seeded) -- long stretches at the opening quickening into the arrival. **Seed variety:** `gated_head` picks among ALL gate-passing heads by the seed, so a different seed is a different gate-clean prelude (breaks the #0125 Goodhart family). **Register/tempo (operator ruling: tessiture are soft TARGETS, no byte-identity):** the `concert` register profile (soprano ~C4-C6 via `arch`, bass ~E2-B3) reached by an engine rewrite (head re-gated), tempo 112. The byte-identity test was dropped per the ruling. |

---

## 1. What this document answers

The operator's decision: **walk before running.** Build the 2-voice forms
(preludes, then the 2-part inventions) each with *serious* variety, before any
3-voice work (fugue/toccata are out of scope — they need 3–5 voices; sinfonias
are the *three*-part inventions, also deferred). That leaves two work streams:

1. **Address the critique** — the piece is predictable: "once you've heard the
   first few bars you know the rest."
2. **Refactor the engine** to make it amenable to new genres *and* to real
   within-genre variety.

And the operator's question: **will (2) resolve part of (1)?**

**Answer: yes, but a narrower and more specific part than first sketched.** The
refactor delivers three things of (1) directly — the **directed climax**, the
**auditionable pipeline** (dynamics/engraving/humanisation the prelude does not
have today), and a **constrained** amount of motor/key variety. But the bulk of
the predictability defeat — a structural bass, a gesture that stops repeating,
broken laps, applied-dominant colour — is **content that lands in slots the
refactor creates**, not something the refactor delivers by itself. So: **refactor
first, shaped by the critique's fix-list, but do not oversell what Phase 1 makes
audible.**

---

## 2. The two roots of predictability

Real-Bach dissection (BWV 846/999/926/847/939/850, full length from `bach.db`)
showed Bach defeats predictability **without changing the figure or the harmonic
motor** — via a *directed trajectory*: a structural bass that walks the whole
span and parks on multi-bar pedal points, a widening registral climax placed at
the dominant, secondary-dominant colour woven through, and a figure-breaking
cadence. Our engine has none of that trajectory. Concretely, two invariants make
our piece fully predictable from bar 1:

- **Root (i) — the harmonic motor.** [`full_prelude.py`](../../src/figuration/fortspinnung/full_prelude.py)
  hardcodes `_ENGINE = "descending_fifths"` for **every** leg, so all sections
  are the same wheel re-keyed.
- **Root (ii) — the surface gesture.** [`figure.py`](../../src/figuration/fortspinnung/figure.py)
  `ride_figure` collapses every mined interval to ±2 or ±1 ladder rungs (`mag =
  leap_reach if |iv|>=leap_threshold else step_reach`), so **every chord gets the
  identical arpeggio contour**.

Compounding them: the **register arch** ([`period.arch_anchor`](../../src/figuration/fortspinnung/period.py))
is a symmetric half-sine peaking at the *geometric midpoint*, decoupled from the
harmonic climax; the **intensity arch** ([`textures._arch`](../../src/figuration/fortspinnung/textures.py))
is *dead* on the shipped path (reached only in the `textures is None` branch of
`step_marks`; the full prelude always passes `_TOUR_TEXTURES`); and there are **no
dynamics at all** because the prelude bypasses `compose()` (finding 0124).

**Fix-list (the critique):**

| id | fix |
|----|-----|
| A | piece-scale structural bass + multi-bar pedal points |
| B | directed climax (widening span, peak at the dominant, live intensity arch) |
| C | applied-dominant enrichment of the wheel, woven through legs |
| D | a figure-breaking cadence flourish (on the 1/16 grid) |
| E | break the verbatim interior laps (finding 0123) |
| ii | the magnitude-respecting rider (stop every chord shipping the same contour) |
| dyn | dynamics/humanisation/engraving (finding 0124) |

---

## 3. The architecture as it really is

Two facts reset the plan from my first sketch.

**There are two separate worlds, and the prelude is in the wrong one.**

- The **`compose()` world** — [`composition_model`](../../src/composition_model/base.py)
  registry: `ResolvedBrief`, `HarmonicGrid`, `FormalPlan`, `Note`, `plan_cadences`,
  `allocate_key_bars`. Four models live here (`imitative`, `figuration`,
  `periodic`, `variation`). An **old** `FigurationModel` already owns the name
  `figuration`, and [`data/genres/prelude.genre.yaml`](../../data/genres/prelude.genre.yaml)
  binds `composition_model: figuration` to it.
- The **fortspinnung tower** — `src/figuration/fortspinnung/`: its own
  `PeriodEvent` stream straight to MIDI, its own head model, its own pipeline.
  `compose_full_prelude` is invoked **only** by `tools/prelude_audition.py` and
  the `prelude_*` tests; it never touches `compose()`, `resolve()`,
  `formal_planner.plan`, the cadence/episode renderers, the humaniser, or any
  writer.

So **"put the prelude behind the registry" is not wiring — it is the single
largest work item.** The registry contract is expressed entirely in
`common.domain` currency; the fortspinnung package imports *none* of it. The
bridge is `PeriodEvent → list[Note]` (deriving each note's local-key diatonic
degree) + a **modulating `HarmonicGrid`** (the open design question of finding
0124) + a single-PAC cadence + inert episodes. Do not call this plumbing.

**The honest layering is a 5-stage pipeline, not a clean 3-layer stack.**
[`voicing.voice_spreads`](../../src/figuration/fortspinnung/voicing.py) is a
cross-layer *precompute* — it runs once over the whole plan and consumes chord
pcs (plan), `figure_span` (renderer), `arch_anchor` floors (arch), and suspend
marks (texture). And harmonic rhythm flows *upward*: `figure_span` (harmonic
rhythm = the surface figure's note-count) and `journey.head_outline` (the key
plan derived by *rendering* the arpeggio) are both **renderer → plan** calls. The
real shape is:

```
plan → arch → figure_span → spine (voice_spreads) → render
```

We can keep this (document the upward dependencies) or invert `figure_span`
(plan assigns durations, renderer fills them — byte-breaking). We must pick one
story; **severing `head_outline` while silently keeping `figure_span` is
inconsistent about which way time flows.** (Note: `head_outline` is on the
*audition* path only — the shipped composer uses the hardcoded `grand_journey`,
not `head_outline` — so the leak is real but not on the composer path, and it
*is* the design's deliberate surface→structure derivation, Schenker's hidden
repetition. "Sever" means "derive the same outline degrees without invoking
`ride_figure`, proven byte-stable," or keep it and document it as an accepted
A009 exception — not "delete".)

**Byte-identity bound.** The refactor is **not** bounded by
`byte_identity_guard_test.py` (its `prelude_C_42` pins the *old* figuration path
via `driver.compose`; fortspinnung has zero references in the driver). It is
bounded by `tests/golden/fortspinnung/s1_low.mid` (`fortspinnung_reproduction_test`)
plus the `voiced=False` assertions in `prelude_voicing_test` /
`prelude_texture_test` / `prelude_render_test`, and the `head_outline==(1,5)`
audition pins.

---

## 4. The seam decision — decide this first

Everything downstream inherits it.

**Fork:** (a) a **thin registry wrapper** — a `FortspinnungModel` behind the base
registry over the *self-contained in-package* fortspinnung pipeline; vs (b) a
**deep rewrite** of the fortspinnung types into `common.domain`.

**Recommendation: the thin wrapper.** Keep `compose_full_prelude` as the pure
core the model wraps, so the `prelude_*` goldens stay valid and the model is a
thin adapter. The registry gives us the genre seam *and* — for free — the shared
`compose()` pipeline the prelude lacks: **dynamics, engraving, humanisation,
faults, scorer** (finding 0124). That free pipeline is what makes the prelude
**auditionable at all**, which the operator (who judges by ear) needs before any
of this can be assessed.

The wrapper's cost, budgeted as a **first-class item**, is exactly:
`PeriodEvent → list[Note]` + the modulating `HarmonicGrid` + a single final PAC +
empty episodes. The registry interface has **seven** abstract members, not one:
`resolve_knobs`, `prepare_exordium`, `journey_labels`, `emit_warnings`,
`generate_pair`, `build_sections`, `render_body` (plus two concrete overridable
ones). Critically, **`plan_spine` must be overridden** — its default
(`allocate_key_bars` + `plan_cadences`) inserts interior cadences, which violates
the one-PAC / no-interior-homecoming law. Register under a **new** key
(`fortspinnung`); `figuration` is taken.

---

## 5. The swappable units — "swap the contents, not the container"

My earlier phrase "promote `render_chord` to a rider strategy" was the wrong
altitude. [`period.render_chord`](../../src/figuration/fortspinnung/period.py) is
the **fixed assembler**: it computes the arch anchor, derives the chord, runs the
pedal-octave rock, branches static-vs-dialogue, and mutates `PeriodThreads`. It
stays fixed. The genuinely swappable units, which **already share signatures**,
are:

- **the lead rider** — `ride_figure | ride_slots`, contract `(head, pcs, anchor,
  reg, seat_pc, follow_from) → (mids, durs)`, already dispatched by `fig.slots`;
- **the bass engine** — `render_accompaniment`'s intensity dispatch
  (`walking/pulse/ornament/classic`).

`static | dialogue` is an **orthogonal** voice-relationship axis owned by the
assembler and the texture map — with a hard by-construction rule: **dialogue
forbids slot riders** (`period.py` assert; `LegTexture.__post_init__`). State
that as a design constraint, not a bug.

**Untangle before promoting riders** (all byte-identical prep):

- **`PeriodThreads` into per-concern bundles** (dialogue / low-register / pedal /
  walk), each owning its own reset. Today `boundary_reset` hardcodes the
  static|dialogue thread taxonomy across two files; a new bass engine with its
  own cross-chord memory (e.g. a structural-bass walk that must *not* reset at a
  texture boundary) has no field and no keep/clear entry. Thread-ownership must
  become part of the rider/bass-engine contract — with the exact keep/clear
  partition preserved for the existing strategies (byte-identity).
- **Make the arch-monotonicity invariant explicit and tested.**
  `voice_spreads` silently assumes "the register arch only ever raises the
  figure" — its floors feed the inner-tone band, and the candidate asserts can
  *empty* if a floor drops. This is a **landmine for fix B**: a directed climax
  that dips a floor below the symmetric arch can make a suspension chain
  geometrically impossible and **silently alter the harmony**. Preserve it, or
  re-validate every voiced+suspended golden under the new floors.

---

## 6. The knob table (critique-shaped)

Variety must reach **harmony and architecture**, not motif/contour (operator
ruling: surface variety is not real variety). The table marks that, plus the
phase and the critique item each knob serves. Note the **missing knob** the
adversarial pass surfaced (the magnitude rider) — without it, even per-leg
engines + a directed climax still ship the identical ±2-rung contour on every
chord.

| knob | varies | critique | reaches arch.? | phase | key caveat |
|------|--------|----------|:---:|:---:|------------|
| **per-leg engine** | the harmonic motor per leg | root (i) | ✅ | 1 | **constrained, not free** — see §9.1 (bend-feasibility, closes-on-1, spinning-only); ships a legality validator + a no-interior-cadence checker |
| **tour shape/length** | the key path travelled | root (i) | ✅ | 1 | cleanest harmony knob; bounded by the head-gate (a longer tour can throw L021 — surface as a compile assert, never weaken the gate) |
| **register trajectory** | where the climax lands | B | ✅ | 1 | re-point `arch_anchor` to a **plan-passed** dominant-leg index, not `len(plan)/2`. **byte-breaking**; must preserve arch-monotonicity |
| **texture arc** | intensity shape across legs | B | ✅ | 1 | re-arm the dead `_arch` **across the leg map** (a global climax multiplier over the per-leg base), not by restoring the `None` branch. byte-breaking |
| **applied-dominant enrichment** | secondary-dominant colour woven through a leg | C | ✅ | 2 | a new data-described "tonicise degree d" transform generalising `_BEND` from seams to interior steps; distinct from engine-choice |
| **bass-plan** | a piece-scale bass line + pedals | A | ✅ | 2 | a **new plan-level layer**, not a per-leg enum — today's `walking` is within-chord, one-leg-only; `pedal_point` is leg-local |
| **lead rider (magnitude)** | the arpeggio contour per chord | root (ii) | surface | 2 | **the missing knob.** Wire the static-only `ride_slots` + add magnitude-respecting riders. Not "architecture", but *the* surface predictability the operator names |
| **per-lap variety** | the surface of repeated laps | E | surface | 2 | content, not delivered by opening the slot; pair with an architecture knob |
| **cadence-gesture** | the terminal flourish before the PAC | D | surface | 2 | 1/16-grid only; a figure-breaking rider at the doorstep (needs the rider knob) |

### 6.1 The same knobs, by value and musical effect

The operator-facing view of the §6 knobs: what each can be **set to**, and what
the **ear** will hear change. Values marked *proposed* are not yet wired — they
are what Phases 1–2 add; the rest read today's constants
(`full_prelude.py`, `engines.yaml`, register profile `low`). A knob touches
"harmony/architecture" or "surface" per §6; both are listed so the effect is
honest about which the operator will actually perceive.

| knob | varies | values or range | effect on the music |
|------|--------|-----------------|---------------------|
| **per-leg engine** | the harmonic motor of each leg | one engine per leg from `engines.yaml`: `descending_fifths`, `descending_step`, `pedal_point`, `imitation_restate` — interior legs restricted to the spinning-only / closes-on-1 / bend-feasible subset (§9.1). Today **every** leg is hardcoded `descending_fifths` | each leg gets its own harmonic gait — a cycle-of-fifths churn, a stepwise rosalia descent, a pedal oscillation, a tonic⇄dominant rock — instead of the same wheel re-keyed at five pitches |
| **tour shape/length** | the key path travelled | an ordered list of (related key, mode) legs ending on the dominant; today 3 interior legs (in C: Am→Dm→G; in Am: C→Dm→Em). Range: which related keys and how many legs, bounded above by the head-gate (a longer tour can trip L021) | how far the piece roams before its one close — a longer/farther tour travels through more colour and contrast; a shorter one stays close to home |
| **register trajectory** | where the climax lands | `arch_anchor` = a leg index (0…legs−1), re-pointed to the **dominant** leg instead of the geometric midpoint; arch depth ±4 semitones. *Peak-placement proposed (byte-breaking)* | the registral swell — the widest, highest span — peaks *with* the harmonic climax, so the piece audibly builds to a point rather than bulging symmetrically in the middle |
| **texture arc** | intensity shape across legs | per-leg intensity ∈ {held, sparse, walking, pulse, ornament} (+ suspend / chords-per-lead / settle-to / solo-tail); today the fixed map held→ornament→sparse→walking→pulse, over which a global climax multiplier rides. *Multiplier proposed* | activity rises and falls — from calm held chords to a driving pulse — shaped to swell at the climax; a dynamic-like contour even before real dynamics exist |
| **applied-dominant enrichment** | secondary-dominant colour inside a leg | a data-described "tonicise degree *d*" transform at chosen interior steps; *d* ∈ the leg's diatonic degrees; count = how many steps take colour. *Proposed* | brief chromatic leaning-tones brighten the harmony and sharpen its pull — richer and more goal-directed, without changing the key plan |
| **bass-plan** | a piece-scale bass line + pedals | a new plan-level layer: bass mode {within-chord walking (today, one leg only) · structural walking across the whole span · multi-bar pedal points} and where the pedals sit (e.g. under the dominant leg). *Proposed* | gives the piece a spine — a bass that walks the whole arch and parks on pedals tells a story under the figure, instead of merely arpeggiating the current chord (the single biggest predictability-defeater in the Bach dissection) |
| **lead rider (magnitude)** | the arpeggio contour per chord | rung reach on the chord-tone ladder: today collapsed to ±1 (sub-step) / ±2 (real move). *Proposed* magnitude-respecting riders map the raw mined interval to a proportional reach (≈ ±1…±`ladder_half`=15 rungs) and wire the currently-static `ride_slots` | the surface figure stops shipping the identical shape on every chord — its contour and reach vary chord to chord, so you no longer know the rest after the first bar (the surface predictability the operator names) |
| **per-lap variety** | the surface of repeated laps | when a leg spins `repeats` times (default 3; the dominant approach `final_repeats`=2): lap mode {verbatim (today) · varied contour / register / ornament per lap}. *Variation proposed* | a repeated leg evolves instead of photocopying, so spinning the wheel N times no longer sounds like a stuck groove (finding 0123 — and exactly the literal repeat the pre-audition repetition gate now flags) |
| **cadence-gesture** | the terminal flourish before the close | the doorstep lock (9 steps, ≈3.9 bars: dominant-seventh ⇄ tonic-six-four over a dominant pedal) plus a figure-breaking cadential flourish on the 1/16 grid. *Flourish proposed* | the arrival reads as an event — the perpetual-motion figure breaks at the doorstep and the close lands as a gesture, not the motor merely stopping |

---

## 7. Phasing

### Phase 1a — byte-identical (the plumbing that must not change a note)

1. **Register a `FortspinnungModel`** behind the base registry: override
   `plan_spine` for the one-terminal-PAC modulating tour; `build_sections`
   returns empty episodes + a single-PAC cadence (so the shared driver loops stay
   inert) and the **modulating `HarmonicGrid`** (the load-bearing new adapter,
   finding 0124); `render_body` is the `PeriodEvent → list[Note]` adapter
   (deriving each note's local-key diatonic degree from the grid). The other
   seams take the figuration-style inert defaults; `generate_pair` returns None.
2. **Name the swappable units** (lead rider / bass engine) inside the fixed
   assembler, and **refactor `PeriodThreads`** into per-concern reset bundles.
   Do **not** touch the static|dialogue branch.
3. **Recipe → data.** Move `_ENGINE / _REGISTER / _MAJOR_TOUR / _MINOR_TOUR /
   _TOUR_TEXTURES / notes` into per-form YAML, **with defaults equal to today's
   constants**. Every promoted invariant migrates from a Python `__post_init__` /
   `_leg` assert to a **YAML load-time validator shipping a rejecting fixture**
   (the falsifiable-validator rule); recipe-legality (engine bends to next key;
   final engine closes on degree 1; suspend needs a dyad floor; spinning-vs-
   cadential) becomes an explicit compile-time check over loaded data — never a
   silent degrade.

*Proof it changed no music:* the `s1_low.mid` golden + the `voiced=False`
assertions stay green. Because the model is a new registry key reached only by a
new genre binding, the existing corpus (the 4 sibling models + the old figuration
prelude) is untouched — the same safe-migration lever that added `periodic` /
`variation`.

### Phase 1b — byte-breaking, ear-gated (the one audible Phase-1 win)

4. **Directed climax (fix B).** Re-point the register trajectory to peak at the
   dominant leg *and* shape intensity across the leg map (re-arm `_arch` on the
   textured path). First make arch-monotonicity a tested invariant and re-prove
   suspension-chain feasibility under the new floors. This regenerates the
   full-prelude goldens and **requires an operator audition** (render `.mid` to
   `D:/Downloads`; do not merge ear-gated texture changes unheard).

**Keep 1a and 1b as distinct sub-phases** — bundling them lets the byte-breaking
climax mask any accidental change in the byte-identical plumbing, destroying the
goldens' value as a regression check.

**What Phase 1 actually makes audible (do not oversell):** the piece **building
to a real peak** instead of a symmetric mid-piece swell; the prelude
**auditionable through the full pipeline for the first time** (dynamics,
engraving, humanisation — finding 0124); and whatever **feasible** per-leg
engine / tour reshuffles survive the bend/cadential constraints. It does **not**
yet defeat predictability: the structural bass, the gesture variety, the broken
laps, and the applied-dominant colour are all Phase 2.

### Phase 2 — content into the slots (the rest of the critique, reusable per genre)

- **Structural-bass layer (A)** — a new plan-level target-note line + multi-bar
  pedals the per-chord bass engine serves. The one fix with no seat today.
- **Magnitude-respecting rider (ii)** — wire `ride_slots` + add riders whose
  contour follows the real interval, defeating the ±2-rung collapse.
- **Applied-dominant enrichment (C)** — the interior `_BEND` decoration transform.
- **Per-lap variety (E)** and the **cadence-gesture (D)**.

These fill the Phase-1 slots and come along when the next 2-voice genre (the
2-part inventions) is added.

---

## 8. Critique coverage

| item | resolved by | phase |
|------|-------------|:---:|
| A structural bass + pedals | new plan-level bass layer | 2 |
| B directed climax | register trajectory + re-armed intensity arch | **1** |
| C applied-dominant colour | interior-`_BEND` decoration transform | 2 |
| D cadence flourish | figure-breaking rider at the doorstep (1/16 grid) | 2 |
| E break verbatim laps | per-lap variety operator | 2 |
| root (i) one re-keyed wheel | per-leg engine + tour-shape knobs (constrained) | **1** |
| root (ii) same contour every chord | magnitude-respecting rider (the missing knob) | 2 |
| dynamics (finding 0124) | the registry wrapper routes through `compose()` | **1** |

So of the critique, **Phase 1 delivers B + dynamics + a constrained slice of root
(i)**; Phase 2 delivers A, C, D, E, and root (ii). That is the precise answer to
"will 2 resolve part of 1": yes — the climax, the auditionable pipeline, and some
motor/key variety — with the rest landing cleanly in the slots the refactor cuts.

---

## 9. Constraints, invariants, and landmines

### 9.1 Per-leg engine legality (do not ship the knob without this)

`plan._leg` asserts each interior leg's wheel contains a chord **rooted on the
next key's tonic** (the bend); on the C-major tour's home→submediant hop, only
`descending_fifths` bends. The **final** leg's circle must **close on degree 1**.
And `pedal_point` / `imitation_restate` are cadential oscillators that would
manufacture an interior close, breaking the one-PAC law. So engine choice is
coupled to journey geometry, to plan position (spinning vs cadential), and to the
final leg. Ship a **legality validator** (spinning-vs-cadential classification +
per-hop bend-feasibility) with a rejecting fixture, and a **falsifiable checker**:
no interior leg contains a dominant-degree step resolving to a tonic-degree step
in the leg's own key. An unbendable engine/journey combo must **throw at compile
time** (no silent fallback) — or auto-splice a connector (`compile_connector`
exists). Decide which (open question §10).

### 9.2 Arch-monotonicity (the silent-harmony landmine)

`voice_spreads` assumes the register arch only ever raises the figure. A directed
climax (fix B) that dips a floor below the symmetric arch can empty the inner-tone
band and **silently kill a suspension chain**. Make it a tested invariant before
touching the trajectory; prefer a trajectory that never dips a floor below the
current arch (peak later, still only raising).

### 9.3 Laws

- **A005 determinism** — the fortspinnung engine is RNG-free and stays so; all
  variety reaches the model through **data**, never render-time RNG; the only RNG
  is the post-engraving humaniser. `render_body` must not touch `content_rng`.
- **A003 rules-as-data** — the recipe becomes YAML; every validator ships a
  rejecting fixture; malformed data throws at source.
- **No-fallback** — illegal recipes throw with a fix-obvious message; never a
  quality-blind degrade.
- **A006 / A009 layering** — `fortspinnung.*` is a lower layer than
  `composition_model`; `FortspinnungModel` importing it is a legal downward
  import (same as `FigurationModel → figuration_renderer`).
- **1/16 grid** (no augmented 8th figures); **one PAC** (no interior homecoming);
  the near-fixed wheel stays a feature (no random chords) — but applied-dominant
  enrichment is in-idiom per the Bach data.

---

## 10. Open questions (to settle before or during Phase 1a)

1. **The modulating `HarmonicGrid` (finding 0124)** — how to translate the
   abstract chord-plan (`PlanStep` key/mode/step) into `HarmonicSlot`s carrying
   the local key at each onset, so `render_body` can derive each note's local-key
   diatonic degree. This is the load-bearing new adapter code.
2. **Do the shared driver loops stay inert** if `build_sections` returns empty
   episodes + a single final PAC, or must the driver learn to no-op episodes for
   this model? Verify the shared cadence loop tolerates exactly one final PAC.
3. **Where does harmonic rhythm live** — invert `figure_span` (byte-breaking) or
   document the upward dependency (the 5-stage pipeline)? Pick one.
4. **`head_outline`** — can the outline-degree derivation be replaced by a pure
   `head → reachable-degrees` function proven byte-stable for every existing
   head? If not, keep the call and document the A009 exception.
5. **Unbendable legs** — auto-splice a connector (knob stays free, a bridge is
   inserted) or compile-time throw (wheel stays pure, legal set shrinks)?
6. **Directed climax vs arch-monotonicity** — is there a trajectory that never
   dips a floor below the current symmetric arch, or is a full re-validation of
   the voiced+suspended goldens required?

---

## 11. Scope

This refactor is **2-voice only**. It does not add 3-voice writing, and therefore
does not enable fugue or toccata (both need 3–5 voices — out of scope). The
near-term genres that share this refactor are the 2-voice figuration forms: the
prelude, then the **2-part inventions** (BWV 772–786). The **sinfonias** are the
three-part inventions (BWV 787–801) — 3-voice — and ride the deferred 3-voice
lift with the toccatas and fugues.

No code is written and nothing is committed on the strength of this document; it
is the plan to be approved or amended first.

---

## 12. fix A — the interior directed bass (design, grounded 2026-07-05)

**Grounding (BWV 939, `.note` sample, C major).** The real structural bass
(1) roots the harmony **low** (C3/C2, dropping to A2, G2 — octave doublings),
(2) **descends in register as the piece builds**, and (3) **parks on a multi-bar
dominant (G) pedal, bars 9–11, while the upper voice climbs** — the widening
climax. Our engine's bass instead sits in a **fixed register band the whole
piece** (`bass.render_bass` comment: "the held register window stays fixed (the
S1 rule): its line is read as roots, not as a melodic descent") — precisely the
"states everything at bar 1" defect.

**Design.** Give the bass a **piece-scale register descent** — the descending
analog of `arch.arch_anchor` (the soprano climb, fix B). Soprano up + bass down
= the span **widens toward the climax**, completing the widening fix B deferred,
and meets the low dominant pedal at the doorstep (peak/plateau = the existing
`climax_span`). Concretely a per-step bass octave-drop reaching −12 at the
climax, applied via a per-step lowered `RegisterProfile` (`bass_base` **and**
`bass_anchor`), threaded through `render_prelude → render_chord` into the bass
rendering only (the figure keeps the arch); default 0 = byte-identical, gated so
`grand` stays pristine for A/B.

**Landmines (why this is L-effort, not a quick edit).**
- **`period.py` exceeds M008** (debt #0127): threading `bass_drop` through
  `render_chord` needs the module split *first*, or the commit hook blocks.
- **Two register mechanisms.** `held/pulse/ornament` place the bass by
  `pc + bass_base` (octave base — the drop **must be a multiple of 12** or the
  pc changes); `broken/sparse/walking/running` centre a ladder on `bass_anchor`
  (any shift recenters). An octave-quantised drop serves both.
- **The pedal-octave rock** (`bass.pedal_octave`) actively lifts a repeated-pc
  held bass **up** (+12) to stay in singing register ("a subcontra dip is
  silly") — the opposite of fix A's descent. It is inert on *changing* pcs
  (returns 0), so the **interior** descent is clean; the tension is only at
  pedals (repeated pc), where low is already wanted. Still, whether the widened
  low bass **sounds** right vs dips too low is an **ear** call (operator).
- **Arch-monotonicity (§9.2)** is about *raising* floors; a descent only lowers
  the bass, never the figure floor — but re-confirm the voiced spine is off
  (1a.1 wraps `voiced=False`, so no suspension floors to empty).

**Status: v1 BUILT + ear-approved 2026-07-05** ("subtle, but yes, the bass
widens"). Built at the **executor** level (`prelude._widen_bass` after
`render_chord`), NOT threaded through `render_chord` — so it sidesteps the
`period.py` M008 debt (#0127) and the pedal-rock coupling above. `bass_climax`
(default False = byte-identical, tower goldens green) is enabled by the
`fortspinnung` genre wrapper. The single octave step is **range-clamped** to the
register's bass floor (`bass_anchor - ladder_half`): the boxed `low` profile
(figure floor 52, bass already at 31) has no room for a full drop, so only the
higher climax-region bass sinks (mean bass 42.7 -> 38.9, no subcontra). Hence
"subtle". **Follow-ups (deferred):** a bolder widening (a wider register profile,
or the soprano arch amplitude fix B deferred); multi-bar interior pedals; the
fuller per-step register trajectory (would need the `period.py` split).
