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
  Bob → Chaz checkpoint; the operator's **B → A ruling** (OD-1): does the
  *reactive* middle voice (sequential layering, approach B) sing, or does
  it demand the deferred joint N-voice solve (approach A)?

*What this requires that "merge the branch" does not address:* the branch
was byte-identical to the 2-voice corpus *by construction* (the fold
reduces to legacy arithmetic for one `reg_off==0` neighbour). After the
rebase onto Forces, that invariant must be re-established — the 2-voice
genres must still hash identically through the consort-aware scoring, or
Forces has silently changed the duet.

## Phase 2 — Forces as a first-class axis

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

Lift lead rotation out of `entry_planner`'s implicit alternation into a
first-class, seed-varied `LeadSchedule` (round-robin / answer-driven /
episodic). This is the expressivity behind "the instruments take turns":
the instrument with the lead voice sounds the lead, so an expressive
handoff schedule is what makes turn-taking read as *conversation* rather
than mechanical alternation. Form-axis, A005 (drawn in the planner,
replayed in the executor), D009 (`phrase_index`-driven).

## Phase 5 — four voices (the horizon)

Prove the stack is N-general, not 3-special, by reaching four. SATB.

- **5a — lift the ceiling.** `voice_count ∈ {2,3}` → `{2,3,4}` in the
  resolver; trace every `== 3` / pair assumption the 3-voice build left.
- **5b — the combinatorics bite at four.** Three voices have three
  pairwise relations; four have **six** (`C(4,2)`). The Phase-1d
  pair-iteration must be genuinely combinatorial, the spacing rules must
  hold across four registers, and the cadence formulas (Phase 1c) must
  voice a four-note arrival. The "never all attack together" rule (3b) at
  four voices is the audible texture marker, not an edge case.
- **5c — approach A becomes pressing.** Sequential layering (B) layers
  one reactive voice against a frozen context; at four voices that is
  *three* reactive voices each blind to the ones layered after it — the
  named gap G1 compounds. Whether four voices demand the joint N-voice DP
  (approach A) is the sharpest form of OD-1, and Phase 5 is where it is
  answered, not deferred again.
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

- **OD-1 — approach B or approach A?** Does reactive sequential layering
  sing, or does co-equal counterpoint demand the joint N-voice DP? Asked
  first at three voices (Phase 1e), answered for real at four (Phase 5c).
  Gates the solver's core shape for the rest of the cycle.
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
