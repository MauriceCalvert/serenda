# v1.7 plan — from the duet to the consort: Texture & Forces

Status: DRAFT, opened 2026-06-23. Supersedes v1.6 (from fault-clean to
musical), which is complete as a cycle: its gate fired (M0 ratified the
drain, 2026-06-20), its clean architectural debts landed bit-identical
(Phase A1/A2), and every *surface variety* lever it queued was closed
**wontfix and re-aimed** — see "Why the duet is the ceiling" below. The
v1.6 residue that is still live (the humanisation validation/stochastic
debts and the Andante horizon) is lifted into this plan as carried debt.

## Where v1.7 starts

v1.6 was the last cycle that lived on the **two-voice harpsichord duet**.
It wrung that surface for variety and calibration and found a hard
ceiling. v1.7 is the cycle that lifts the engine off the duet: it makes
**Texture** (how many voices, how they align in time) and **Forces**
(what timbre carries each voice) first-class axes, lands the work that
is already built but split across two branches, and generalises the whole
stack to N voices with **four voices as the proving horizon**.

### Why the duet is the ceiling

The blandness diagnosis closed in v1.6, and it did not point where the
plan first guessed. The three surface levers — #0061 (every episode
transposes by the same `+1`), #0058 (the one rest-seam parallel), and
above all **#0070** (a distinctive subject head is inaudible because the
episode figuration is head-agnostic, *"the real lever on blandness"*) —
were all dispositioned **wontfix**, #0070 explicitly *re-aimed* by the
2026-06-22 operator ear ruling. The lesson: calibrating the duet's
surface cannot break a ceiling that **is** the duet. Every output is the
same two lines on the same instrument; no figure-vocabulary or
transposition tweak changes the heard *medium*. So v1.6's deferred
Phase B/D figure-vocabulary lifts are **not** the next move — they are a
horizon the ear has not yet asked for (carried debt, below). The next
move is texture and forces.

### The two lines to converge

The work this cycle formalises is already half-built, on two branches
that have not met:

- **Forces** — the instrument and playability models — is **on master**:
  the compass model (range = effortless compass, tessitura dropped),
  organ / cello / oboe / bassoon / bass viol / recorder profiles, and the
  two open playability findings **#0074** (compass clamp per voice,
  READY) and **#0075** (full-reach polyphony leap model, BLOCKED on #74).
- **Texture** — the third voice — is **stranded on branch
  `claude/cool-mccarthy-23b1da`**, 5 commits behind master and unmerged.
  It composes a 3-voice sinfonia end-to-end (T0/T1a/T1b through the
  frozen-multi-voice solver), but it predates the Forces work and must be
  rebased onto it. Rulings TV-1/2/3 (sequential layering; SAT recorder
  consort; `forces:` as a declarative genre axis) stand.

Converging these two lines, on master, behind one canonical model, is
Phase 1. Everything else builds on the converged stack.

## The canonical structure (normative for this cycle)

"Voice/instrument interaction" is **not one axis**. It factors onto the
four orthogonal axes the genre-pluralism charter already named, and the
factoring is normative for the whole cycle. The first deliverable of
Phase 1 is the design doc that makes it so:
`docs/Tier3_Design/voice_instrument_model.md`.

```
GENRE = point in ( Form × Texture × Forces × Idiom )

  Form     composition_model   — the spine grammar + the lead-rotation schedule
  Texture  voice_count + simultaneity — how many lines, how they align in time
  Forces   instrumentation     — what timbre carries each line, and whether it moves
  Idiom    national style      — ornament/diminution dialect (untouched this cycle)
```

What each axis owns, and where it lives:

- **Form** owns the *line logic* — the spine, and **the lead-rotation
  schedule**: which voice is melodically primary and where primacy hands
  off. Today implicit in `entry_planner`; Phase 4 lifts it to a
  first-class `LeadSchedule`. This is the only part of "taking turns"
  that is compositional.
- **Texture** owns the *temporal alignment of lines*, expressed on the
  merged attack grid (#0057): `voice_count`, and `simultaneity ∈
  {independent, mixed, chordal}` (the demoted-homophony knob), and the
  **max-coincident-attacks** rule — *at most `voice_count − 1` voices may
  share an attack offset* (the "never all attack together" constraint).
  Texture also sets **the bass's role**: in imitative texture the bass is
  a *true voice* (it states the subject, it contends); in figural/chordal
  texture it is a *continuo bass* — foundational, harmonically determined,
  not a co-equal contrapuntal voice. This distinction is the load-bearing
  exception to OD-1 (the joint solve runs over co-equal *contenders*, and
  a continuo bass is not one). It is already latent in the models:
  `FigurationSpec` reads as *"lead_voice = the figuring upper voice; the
  other supports the bass"*, and variation/ground fixes the bass as the
  given substrate.
- **Forces** owns the *timbre carriage*: the declarative `forces:` list,
  and the **binding** voice → instrument. The binding is the new data
  object: `static` (a constant `dict[voice → Instrument]`, today's
  `Scoring.assignments`) or, only for the concertante case, a `schedule`
  of `(bar_span, dict)` — gated behind OD-2.
- **Forces × Texture couple through playability.** The axes are
  orthogonal in intent but not in realizability: a single keyboard
  imposes a *cross-voice* physical constraint (two hands, hand-span, staff
  reconciliation) that one-instrument-per-voice consort dissolves. That
  coupling is exactly finding **#0075**, and it is the one genuinely new
  seam this cycle builds.

The taxonomy that opened this cycle maps with **no new `composition_model`**:

| case | voice_count | simultaneity | forces | binding | phase |
|---|---|---|---|---|---|
| consort, rotating lead | N | independent | N mono instruments | static | 1 |
| keyboard chords over bass | N | chordal | 1 keyboard | static | 3 |
| >N instruments, rotating | N | any | M > N | **schedule** | deferred (OD-2) |

## Phase 1 — converge: three voices on master

Land the 3-voice consort end-to-end on master, behind the canonical model.

- **1a — rebase + reconcile.** Rebase `cool-mccarthy` onto master, so the
  3-voice solver meets the Forces/compass work. The consort scoring
  (`forces: [recorder_soprano, recorder_alto, recorder_tenor]`) must
  resolve against the master instrument profiles, not the pre-Forces
  stubs it was written against.
- **1b — finish the layering.** The remaining T1b steps from the texture
  build: the middle-voice **layering pass** (build `FrozenNeighbour`s for
  the solved outer pair and call `solve_episode_voice(frozen_neighbours=
  (soprano, bass))` for the middle across episode+entry spans; assemble
  three voices in the renderer), plus the middle's own register /
  opening-octave / figuration budget.
- **1c — N-voice cadence (was T2).** Drop the cadence renderer's
  `assert len == 2`; render cadences over the present voice set.
- **1d — N-voice checker (was T3).** Run the vertical rules over
  `_all_voice_pairs`, not the hard-coded pair. **This is mostly pre-paid:**
  v1.6's A1 Strasheela applicator (`for_simultaneous_pairs`) was built so
  the checker iterates voice pairs from one place — Phase 1d is wiring N
  pairs through it, not re-writing the rules. Note A1 as the down-payment.
- **1e — the gate (was T4).** Compose the sinfonia at the converged head;
  Bob → Chaz checkpoint. Per the 2026-06-23 ruling (OD-1) approach B is
  **interim, not the destination** — so this gate no longer asks *which
  architecture*; it asks only whether B-on-three **sings well enough to
  ship as an interim consort release** while approach A is built. If the
  reactive middle is audibly an afterthought even at three voices, A is
  pulled forward instead of shipping B.

*What this requires that "merge the branch" does not address:* the branch
was byte-identical to the 2-voice corpus *by construction* (the fold
reduces to legacy arithmetic for one `reg_off==0` neighbour). After the
rebase onto Forces, that invariant must be re-established — the 2-voice
genres must still hash identically through the consort-aware scoring, or
Forces has silently changed the duet.

## Phase 2 — Forces as a first-class axis

**Status (2026-06-23): DONE.** 2a closed #0074; 2c landed the static
binding + registry validation; 2b delivered the keyboard span veto + the
schema validator (the #0075 Phase-3-enabling slice; viol geometry +
per-actuator max_leap are the documented #0075 residual). The
consort-below-floor breaches the clamp exposed are filed as #0079.

Make instrumentation declarative and close the playability findings.

- **2a — #0074 compass clamp (READY).** Each voice clamps to its
  instrument's effortless compass at the driver, per the compass model.
- **2b — #0075 the Forces × Texture playability seam (BLOCKED on #74).**
  The cross-voice constraint: can this Texture be *played* on this Forces?
  For a consort it is vacuous (one line per instrument); for a keyboard it
  is the two-hands / hand-span / staff-reconciliation veto on the merged
  grid. Build it once, here, as a Forces-conditioned veto during the solve
  — it unlocks Phase 3 and all keyboard >2-voice work. Ships with the
  fixture it must reject: a simultaneity no two hands can hold.
- **2c — the binding object.** Formalise `Scoring.assignments` as the
  `static` binding of the canonical model; `forces:` becomes the genre-YAML
  surface (A003), validated against the instrument registry.

## Phase 3 — the chordal texture (the demoted homophony)

**Status (2026-06-23): 3a + 3b DONE; 3c FILED as #0080.** The knob and the
max-coincident-attacks guard landed; 3c (the chordal homophony generator)
needs a chord *voice-leader* — a naive block-chord stamp makes parallel
fifths the checker rejects, so 3c couples to the approach-A joint solve
(Phase 5c), exactly as the note below foresaw. All scaffolding (3a knob,
3b rule, 2b veto, grid `chord_pcs`) is in place; #0080 is the build.

The case-3 texture: voices that attack together as intervals over a bass,
on the existing single-keyboard Forces.

- **3a — the `simultaneity` knob.** `independent` (today) | `chordal` |
  `mixed`, read by the grid solve.
- **3b — the max-coincident-attacks rule.** At most `voice_count − 1`
  voices share an attack offset (the "never all attack together"
  constraint), enforced at generation (D010 *prevent*) with a checker
  common-offset guard (D013) as the falsifiable detector.
- **3c — realised on keyboard.** Depends on the Phase-2b seam: chordal
  spans must be hand-reachable and reconcilable to two staves.

*What this requires that "stack the voices" does not address:* chordal
texture is where the merged-grid joint solve earns its keep — the chord is
a vertical the solver must voice as a unit under the spacing/parallel
rules, not three lines that happen to coincide. If approach B (reactive
layering) survives Phase 1's gate for *independent* texture, chordal
texture is the case most likely to force approach A.

## Phase 4 — the lead-rotation schedule (Form)

**Status (2026-06-23): DONE (machinery), default conservative.** The
first-class `LeadSchedule` landed: `round_robin` reproduces the historical
alternation byte-identically (the default, so the corpus is untouched) and
`woven` is the seed-varied strategy, opt-in via the `lead_strategy` knob
and ready for the operator to audition and flip. The named further
strategies (answer-driven, episodic) plug into the same object.

Lift lead rotation out of `entry_planner`'s implicit alternation into a
first-class, seed-varied `LeadSchedule` (round-robin / answer-driven /
episodic). This is the expressivity behind "the instruments take turns":
the instrument with the lead voice sounds the lead, so an expressive
handoff schedule is what makes turn-taking read as *conversation* rather
than mechanical alternation. Form-axis, A005 (drawn in the planner,
replayed in the executor), D009 (`phrase_index`-driven).

## Phase 5 — four voices (the horizon)

Prove the stack is N-general, not 3-special, by reaching four. SATB.

**The working dimension is three, not four (operator, 2026-06-23).** Given
the continuo-bass exception, the only texture with *four simultaneously-free
co-equal voices* is dense four-voice free counterpoint — no continuo bass,
no voice frozen on a subject entry: the **intense fugue** (a stretto climax,
a four-voice ricercar in full flight). Everywhere else K caps at three: a
4-voice continuo/chordal/dance texture freezes the bass (3 contenders); a
normal 4-voice fugue has ≥1 voice stating the subject (≤3 free); the 3-voice
consort is 3 by definition. So **joint-3 is the workhorse, and it is the same
solver in Phase 1 and Phase 5** — the joint-3 DP that gives the consort its
co-equal middle voice is the identical solver that covers every 4-voice
continuo texture (freeze the bass into context). "Approach A for four"
therefore mostly reduces to "joint-3 with the bass frozen"; genuine joint-4
(or the pair-hybrid that approximates it) shrinks to the single intense-fugue
corner.

*This does not make joint-3 cheap.* A joint DP's per-column transition cost is
`states × candidate-verticals`. The state carries each voice's **two** most
recent attack pitch levels (the melodic-shape costs look two attacks back — see
`PairState` in `episode_solver`), so a faithful joint-K state is `domain^(2K)`
and the transition is `domain^(2K) · domain^K = domain^(3K)` — for K=2 that is
the `domain⁶` the existing pair loop runs, and **K=3 is `domain⁹`**, not the
`domain⁶` an earlier draft of this plan guessed. But `domain` here is *diatonic
pitch levels* (~7–13, measured), not chromatic, and — decisively — **the
production solver is already a beam search** (`solver_config.yaml:
beam_width = 500`): each column keeps ≤ `beam_width` states, so the per-column
cost is bounded at `beam_width · domain^K` regardless of the naive blowup. The
naive unpruned DP is therefore irrelevant; the live question is **beam
adequacy** — how many legal states arise per column before the prune, and so how
small a fraction the fixed beam keeps as K grows.

**Measured — the Phase-1 tractability spike (`tools/tractability_spike.py`,
`src/episode/joint_tractability.py`), on 57 real sinfonia episodes:**
- `domain` D = **7–13** diatonic pitch levels/voice; per-transition wall =
  **4.61 µs** (measured on the production pair solver).
- **K=2 already prunes hard and is operator-approved:** up to **5 501** legal
  states/column (mean ~640) against the 500-wide beam — it already keeps only
  ~9 %, and that is the ratified sinfonia.
- **K=3** reaches up to **~184 k** states/column (mean ~6 k; the count-only
  model under-reports the real solver ~2×, so true ≈ double). The same 500-beam
  would keep ~0.3–8 %.
- **Compute is feasible:** ~1.6 s/episode → **~18 s/piece** at beam = 500;
  raising the beam to restore K=2-like coverage scales the cost linearly
  (beam ≈ 2 500 → ~90 s/piece — heavy but viable).

So the spike's verdict inverts the plan's framing: **joint-3 does not "live or
die" on compute — it is feasible. It lives or dies on whether a 500-wide (or
modestly widened) beam still *sings* at the thinner coverage.** That is an EAR
question, and there is good prior: K=2 already runs at ~9 % beam coverage and
the operator accepted it. The spike thus de-risks approach A: build it, and let
the ear set `beam_width` for three voices. K=4 (the lone four-contender intense
fugue) is the only case where even the beam cost bites hard — beam search
mandatory there, as already ruled (5c).

- **5a — lift the ceiling.** `voice_count ∈ {2,3}` → `{2,3,4}` in the
  resolver; trace every `== 3` / pair assumption the 3-voice build left.
- **5b — the combinatorics bite at four.** Three voices have three
  pairwise relations; four have **six** (`C(4,2)`). The Phase-1d
  pair-iteration must be genuinely combinatorial, the spacing rules must
  hold across four registers, and the cadence formulas (Phase 1c) must
  voice a four-note arrival. The "never all attack together" rule (3b) at
  four voices is the audible texture marker, not an edge case.
- **5c — build approach A (the joint solver).** A is mandatory here
  (OD-1, ruled). B fails at four for a structural reason: the inner voices
  (alto, tenor) are where four-part counterpoint lives — they must avoid
  faults against *both* outer voices *and each other* — and B solves them
  one at a time against frozen context, so each is blind to the ones
  layered after it and can box them into a fault with no backtracking
  across the seam. The open sub-question is A's **granularity**, and the
  ear decides:
    - *joint-pair hybrid* — outer pair solved jointly (the #0057 merged
      grid), then the **inner pair solved jointly against the frozen outer
      pair**. Makes alto and tenor co-equal *with each other* — where the
      clashes actually are — at a DP state space of `domain²` per column,
      the same order as today's pair solve.
    - *full joint* — all free voices solved at once: state = a tuple of K
      pitch-levels per column, `domainᴷ`, beam-search territory. Adds only
      the outer voices yielding to the inner — a smaller gain at much
      higher cost.
  **Recommendation: build the hybrid first**, escalate to full joint only
  if the ear hears the outer voices as rigid. *What the goal requires that
  this does not yet address:* A was deferred originally because the joint
  DP's cost is unproven — so the build **opens with a tractability spike**,
  and the spike measures **joint-3 first** (the workhorse — its legal-state
  count and solve time on a real episode), because that is the dimension
  nearly every texture uses; only then the four-contender case.
  **DONE (Phase-1 spike, 2026-06-23):** measured on 57 real sinfonia episodes
  (`tools/tractability_spike.py`). Joint-3 is compute-feasible (~18 s/piece at
  beam = 500, 4.61 µs/transition); the production solver is already a beam
  search, so the gate is beam adequacy/quality, not the DP cost. Numbers and
  verdict in the Phase-5 preamble above. K=4 remains beam-mandatory.
- **5d — the medium that proves it (OD-3).** SATB consort first (cheapest:
  one line per instrument, no cross-voice playability), with keyboard
  four-voice — the hardest two-hands reconciliation — gated on whether the
  Phase-2b seam scales to four lines on ten fingers.

## Carried debt (lifted from v1.6, off the texture critical path)

These are real and ruled, but the ear has not put them ahead of texture.
Pull into this cycle only on OD-4.

- **CD-1 — humanisation validation corpus (v1.6 C2).** Compare humanised
  output against the transcribed Bach performances under
  `docs/Tier6_Reference/andante/viterbi/bachsamples/`. Until done, the
  intensity profiles are hand-tuning, not measurement.
- **CD-2 — humanisation stochastic / live RNG (v1.6 C3).** Reinstate the
  dropped stochastic-drift / touch-variation models as a true render-time
  RNG draw — legal past the engraving boundary per the 2026-06-22 ruling
  (A005 bounds the engraved music, not the performance). Gated on CD-1:
  add only if the deterministic layer reads as mechanically regular
  against the samples. Fresh seed per render, logged for replay, pin opt-in.
- **CD-3 — the Andante figure-vocabulary horizon (v1.6 Phase D).** The
  28K diminution table and the 30+ Viterbi cost-term audit. Triggered only
  by an explicit "the figures themselves are the ceiling" verdict — which
  the #0070 re-aim suggests will not come before texture is exhausted.

## Operator decisions (v1.7)

- **OD-1 — RULED (operator, 2026-06-23): approach A is the destination.**
  Sequential layering (B) cannot be the long-term solver; the joint
  N-voice solve (A) must be built, and is **mandatory at four voices**
  (Phase 5c). B stays only as interim three-voice scaffold (Phase 1) that
  exercises the surrounding N-voice plumbing — cadence, checker, Forces,
  the binding — against a working piece while A is built. *What survives
  from B:* the frozen-multi-voice context fold (T1b sub-step 2) is
  permanent — A reuses it to honour fixed subject/answer entries; only the
  *greedy sequential layering of the free voices* is thrown away. The one
  open sub-question is A's granularity (joint-pair hybrid vs full joint) —
  Phase 5c, recommendation hybrid-first.

  *The continuo-bass exception (operator, 2026-06-23).* A solves the
  **co-equal contenders**, not `voice_count`. Freezing a voice is B's sin
  only when the voice is a *peer*; freezing a voice that is legitimately
  *prior* is correct. So a continuo bass (figural/chordal texture), a
  ground bass (variation), and a voice currently stating the subject all
  stay **frozen context** — A's `FrozenNeighbour` input, not a free
  dimension. The joint dimension K is therefore the co-equal count, which a
  continuo bass and any fixed entry both reduce below the voice count. The
  `domainᴷ` full-blowup needs four *simultaneously-free co-equal* voices —
  which continuo and subject entries prevent — so this exception is what
  keeps A tractable.
- **OD-2 — is dynamic orchestration composition or performance?** The
  case-2 time-varying binding. If a voice merely changes *timbre* (same
  pitches), it is performance and may be render-time. If "tutti" *adds
  doubling notes*, it is composition, deterministic, in the `.note` — the
  concertante case the charter held OOS. Until ruled, the binding stays
  `static` and case 2 is out of scope.
- **OD-3 — which medium proves four voices?** SATB consort, keyboard, or
  both — and in what order (Phase 5d).
- **OD-4 — pull any carried debt into this cycle?** Default: no — texture
  first; revisit after Phase 3.

## Acceptance (cycle)

The 3-voice consort composes end-to-end **on master** behind the canonical
model, Bob high-confidence clean and operator-accepted by ear (Phase 1);
the 2-voice corpus still hashes identically through Forces-aware scoring;
`forces:` is declarative and the playability findings #0074/#0075 are
closed with the fixtures they reject (Phase 2); a chordal texture is
audible and never sounds a full-tutti attack (Phase 3); lead rotation is a
seed-varied plan, not mechanical alternation (Phase 4); and **a four-voice
piece composes** with the combinatoric pair/spacing/cadence rules holding
(Phase 5). Suite green and `validate.py` OK before every commit;
deterministic cross-run hashes hold on the engraved layer.

## Ground rules (unchanged from v1.6)

One commit per milestone; `validate.py` + full pytest before every commit;
doc drift fixed in the same commit; every validator ships a fixture it must
reject; texture/forces generator changes audition in the lab before any
default moves; concrete repros become findings (next free id #0076); soft
terms cannot close a finding whose target is structurally pinned — fix at
the layer that can satisfy the requirement. The realisation layer stays
deterministic up to the engraving boundary (A005); humanisation past it is
the one sanctioned RNG exception.

## Architectural-hygiene cycle (opened 2026-06-24)

Operator finding: issue-resolution time is rising steeply, driven by code
bloat — `episode_renderer.py` (2726 lines, one 1097-line function, 22%
direct test coverage) and `episode_solver.py` (2494) lead, but a deep
four-front analysis re-aimed the cause: the real taxes are **forked logic
that must be hand-synced** (#0087 parallel detection, #0088 constant drift),
**god-functions that block local reasoning**, **cross-file duplication
forcing lockstep edits**, and **dead-code noise** (#0089, all in the
hardest-churned packages). Pure file-splitting was rejected — it would have
targeted the *least*-churned big file (`episode_solver`, additive and
62%-tested) and left the god-functions and forks intact.

### Operator rulings (2026-06-24)

- **Constants — tiered by reach** (amends the CLAUDE.md law): cross-module /
  normative → `common/constants.py`; single-module → module-private;
  single-function → local. No inline magic numbers; no constant duplicated
  across files.
- **Side effects — pure core, I/O at edges**: domain / realisation functions
  become pure (return values, no hidden mutation, no module-level mutable
  state); I/O confined to driver / writers (A006); the humanisation
  render-time RNG stays (past the engraving boundary); accumulator threading
  via explicit returns is permitted.
- Interface surfaces expose only what is necessary (`__all__`, privatise
  helpers); large modules split behind a **preserved public import surface**
  so siblings never need editing; DRY applied universally.

### Wave plan (each agent owns disjoint files; behaviour byte-identical)

The enabling guard is the **engraved-score byte-identity test** — the same
hash-identity infrastructure F0086 calls for ("land it first as the guard").
Every extraction is proven against it; the humanisation pass is excluded.

- **Wave 0** (parallel): byte-identity guard (new `tests/` only) ∥ dead-code
  deletion #0089 (`subject_generator/` + `planner/`).
- **Wave 1**: cross-cutting hygiene — tiered constants #0088 + parallel-
  detection dedup #0087 + verbatim-copy DRY + the figuration/gait/ground
  shared emit-tail. Cannot shard (touches all of `src/`); byte-identity gated.
- **Wave 2** (parallel by subsystem): `episode/` split (renderer phases +
  solver cost/constraint/path/pair modules, melodic cost-term unification)
  ∥ `figuration/` shared skeleton + interface + purity ∥ `subject_generator/`
  internal split + interface + purity. Each preserves its public import
  surface; byte-identity gated.

The module-split / interface-tightening / purity-audit work items (no single
defect repro) are tracked in `workflow/todo.md`; the forked-logic, constant-
drift and dead-code defects are findings #0087–#0089. Next free id #0090.
