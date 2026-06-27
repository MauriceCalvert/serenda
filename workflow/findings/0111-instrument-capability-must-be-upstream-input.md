---
id: 111
slug: instrument-capability-must-be-upstream-input
severity: high
scope: architecture/forces+generators
rules: [D008, D010, A006, A007, D004, A005]
blocked_by: []
disposition: implemented
---

# The engine is keyboard-first: instrument capability must be an upstream generation input, not a downstream veto

## Thesis (operator, 2026-06-27) — CONFIRMED by an 11-agent audit

"The engine was designed for keyboards, which have few range restrictions. Now
that we have instruments with much tighter ranges — and some that cannot even
play a chromatic scale — the whole thing is back-to-front."

Eight readers (one per pipeline stage) + three architects (chromatic-reductio,
ports-and-adapters, pragmatic-migration lenses) returned **confirmed /
confirmed-with-nuance, high confidence**. The engine consults the instrument at
only TWO boundaries — the subject span clamp at the front (#0098/#0074) and the
checker range gate at the back — while the entire generative middle (exordium,
entry, harmonic grid + spelling, episode, cadence, chordal) composes in an
instrument-blind degree/diatonic-pitch frame that implicitly assumes a wide,
fully-chromatic keyboard. Instrument capability lives as a DETECT-side veto
library (`forces/playability.py`: `harmonic_veto`, `leap_veto`, `vertical_veto`)
with almost no callers. That is the D010 inversion (guards detect what was never
prevented) plus a D008 violation (downstream fixes).

## The non-chromatic case is the reductio that proves it

Range-clamping (the #0098 pattern) keeps a line *between* `lo` and `hi`; a
natural brass needs its *pitch set* restricted to a harmonic series — a sparse,
gapped, **non-octave-periodic** frozenset (`natural_harmonics`,
playability.py:272). Three reasons this is categorically harder than tight range,
not merely tighter:

1. **Not an interval.** `domain.Instrument` (domain.py:81-138) carries only
   `[sounding_low, sounding_high]` + a soft tessitura — no field can hold a set,
   so the constraint cannot even reach generation through the model the planners
   read. A subject can be in-range and span-legal yet land on pitch classes a
   trumpet cannot lip.
2. **No octave repair.** The only register repair anywhere is whole-octave
   (`best_octave_shift_into_compass`, episode_renderer.py:84-132); the series is
   not octave-periodic, so an octave shift can never move a note onto it — the
   same primitive that fails #0110, now wrong *in principle*.
3. **It is a harmony constraint, not just register.** `spell_lines` raises
   leading tones and the V/V secondary dominant (harmonic_planner.py:95-103,
   259-330) with zero instrument awareness — manufacturing exactly the off-series
   accidentals a valveless brass cannot produce.

The reductio's reductio: for a monophonic brass line the constraint is **neither
prevented NOR detected** — `harmonic_veto` has zero callers, and its one nominal
home `body_can_hold` short-circuits `len(pitches) <= 1 -> True`
(playability.py:504-505) *before* the harmonics check, so a single-line consort
voice never reaches the lock. The piece would engrave an unplayable note and the
green gate + the byte-identity guard would pin it as canonical.

## The seam to build from (#0098/#0074 — instrument-first done right)

`subject_generator/generate.py:79-157`: `_compass_span_budget` reaches the
instrument through its data (`brief.forces` -> YAML range ->
`max_diatonic_span_for_semitones`) to a hard span budget, gated by
`_pair_seats_in_forces`; and it collapses to a no-op for the keyboard
(`forces is None -> None/True`), so the corpus is byte-identical. Its limits:
RANGE/WIDTH only, SUBJECT only — it cannot express a pitch SET and does not reach
the CS, exordium, entry, episode, cadence, or the spell raises.

## Canonical architecture: a capability PORT carried by the domain

Generalise #0098 from width to a per-voice **allowed-pitch SET**, threaded as a
generation INPUT, with the keyboard as the all-permissive degenerate value.

- **Domain field (the one missing piece):** add `harmonics_fundamental: int|None`
  to `domain.Instrument` (data already in the YAML + `ActuatorReach.harmonics`,
  but it cannot flow through the object the planners read).
- **One value object per voice**, built once at brief/scoring time:
  `VoiceCapability { compass, planning_band, playable_pitches: frozenset|None,
  max_leap, max_simultaneous }`. `playable_pitches = None` means "all pitches in
  compass" — every chromatic instrument and the keyboard. A **range is the
  contiguous degenerate case of an allowed set; a harmonic series is the general
  case.**
- **Every generator receives it and chooses from it** (the per-note analogue of
  the subject's per-line span clamp): the episode legal-pl enumeration
  (`_voice_legal` solver_pair.py:268, `_find_path` solver_path), the
  subject/continuation/CS solves, the chordal interior solve, and `spell_lines`
  filter/snap candidate pitches to the carrying voice's set BEFORE choosing.
- **Invert "the skeleton is authoritative."** Today the compass-fit pl band is
  overridden by knot-pl widening (solver_pair.py:221, solver_path.py:902); for
  scored forces the body clamps the widening, not the reverse (this is the #0110
  register-authority consolidation). Keyboard set = everything -> widen unchanged
  -> byte-identical.
- **Wire the detect side as the falsifiable backstop:** add an
  `off-harmonic-series` fault kind and call `harmonic_veto`/`leap_veto` from the
  checker (today: zero callers) so prevention has a red-gate net.

#0112 and #0110 are SYMPTOMS of this finding; the prior episode register-authority
audit is the same inversion seen on one stage.

## Phased plan — RANGES FIRST, trumpet-ready seam (operator directive)

The directive: build the range dimension now; shape the seam so natural brass is
a later drop-in, not a re-architecture. Because capability is modelled as a
SET-valued port from day one (range = contiguous fill), Phase 2 only changes the
thing CONSTRUCTING the set, not any generator interface.

**Phase 1 (ranges only):**
- Stage 0 — plumbing, byte-identical incl. consort: add
  `Instrument.harmonics_fundamental` (unused) and `Scoring.voice_pitch_set(v)`
  /`VoiceCapability`; `playable_pitches=None` everywhere. No consumer yet.
- Stage 1 — fix the CS keyboard hardcode (the cheapest real range bug):
  `countersubject.py:495-502` derives CS tessitura from `HARPSICHORD_RH_LOW/HIGH`
  unconditionally; #0098 re-spans the subject but leaves the CS on the keyboard.
  Bind it to the carrying voice's compass. Keyboard = harpsichord hand = no-op;
  ear-gate + regen consort CS goldens only.
- Stage 2 — make the compass authoritative + collapse the register deciders:
  thread `VoiceCapability.compass` into the episode/entry/exordium octave
  selectors as a HARD clamp, and clamp (not override) the knot-pl widening for
  scored forces. This is the #0110 fix at source. Riskiest step — a contract
  change — ear-gated; keyboard wide union -> no-op -> byte-identical.

**Phase 2 (trumpets — LATER):**
- Wire `harmonic_veto`/`leap_veto` into the checker (+ rejecting fixtures); fix
  the `body_can_hold` `len<=1` short-circuit so a monophonic line reaches the
  lock. (Turn silent -> red BEFORE any brass genre.)
- Fill `playable_pitches` from `natural_harmonics`; feed it into the solver
  legal-pl enumeration and condition `spell_lines`/dominant-prep raises
  (snap-to-nearest-partial or decline). Generator interfaces unchanged.

## Discipline — the iron rod (D008 / D009 / D010, operator 2026-06-27)

Every stage of this refactor is bound by the three generator laws, applied
without exception. The whole point is to replace a detect-and-correct lattice
with prevention; a half-applied rod rebuilds the lattice.

- **D010 (generators prevent, guards detect).** Capability is a generator INPUT
  that bounds the choice set BEFORE selection — the solver enumerates only
  in-compass / in-`playable_pitches` candidates, so an unplayable pitch is never
  produced. The checker range fault and (Phase 2) `harmonic_veto` are BACKSTOPS
  that must NEVER fire on a composed piece. Acceptance test: with the checker
  disabled the output is still 100% in-capability; the guard is redundant with
  the generator's guarantee. CI gate: assert ZERO range/series faults across the
  corpus. The tell that the rod held: wiring the guards changes not one in-corpus
  note (if it does, prevention leaked).
- **D008 (no downstream fixes).** The correction lattice is DELETED, not
  extended: `_uncrossed_opening_knots`, `_octave_shift_if_needed`,
  `_decouple_locked_knots` (#0017), the emit-time `best_octave_shift_into_compass`
  block-seat, the #0066 "accept the crossing over an off-instrument note"
  surrender, the "skeleton is authoritative" knot-pl widening. NO
  snap-to-nearest-partial / octave-fold fix-function ("any function that fixes
  things is illegal; fix at source"). Each decision is made once at the earliest
  stage that owns it (register -> one planner authority; pitch-set -> the solver
  domain; span -> generation #0098) and never repaired later. No legal choice ->
  surface infeasibility (UNSAT), never paper over it.
- **D009 (generators use phrase_index).** Every capability-aware generator stays
  keyed on `phrase_index`, so the constraint is applied per phrase position as a
  deterministic function of `(phrase_index, capability, brief)` (A005) — never a
  piece-wide post-pass. The allowed set is consulted at the phrase-indexed grid
  position (so it may be position-dependent — looser into a cadence) and stays
  reproducible because it keys on `phrase_index`, not accumulated mutable state.

Enforcement: any change that adds a downstream corrector, a fix-function, or a
guard that fires in normal operation is rejected in review; the falsifiable
backstops ship with rejecting fixtures AND a corpus-wide zero-fire assertion.

## Progress (road 3, 2026-06-27)

**Stage 0 — DONE (byte-identical, incl. consort).** The capability PORT is built
and threaded: `Instrument.harmonics_fundamental` / `physical_max_leap` /
`max_simultaneous` flow from the YAML actuator through the object the planners
read (`driver._capability_fields`); `Instrument.playable_pitches()` returns the
natural-harmonic SET for a brass and `None` for every chromatic body;
`VoiceCapability {compass, planning_band, playable_pitches, max_leap,
max_simultaneous}` and `Scoring.voice_capabilities()/voice_capability(v)` build it
once at scoring time (A007: compass/band reuse the body-grouped methods). No
generator consumes it yet -> keyboard + wind-trio sinfonia .note byte-identical.
Falsifiable fixtures: `tests/voice_capability_test.py` (a natural trumpet rejects
an in-compass off-series pitch through the port; the seam is real, not a stub).

**Stage 1 — DONE.** `countersubject._cs_tessitura_compass` binds the CS tessitura
to the tightest SCORED voice's compass for a consort (the #0098 subject principle
lifted to the CS, A006), keyboard = `HARPSICHORD_RH_LOW/HIGH` no-op. Keyboard and
wind-trio byte-identical; a recorder consort's CS now sizes to the recorder, not a
36-semitone keyboard hand.

**Stage 2 — NOT landed; confirmed a STAGED REFACTOR, not a localized fix.** Two
prevention levers were built and reverted after measuring:
1. *Clamp knots to the body-union compass at construction* — keyboard
   byte-identical, fixed duo seed 42 (4->0 with the free-tail clamp), but
   over-constrains the joint solve: consort seed 7 went INFEASIBLE -> window
   escalation -> **compose hang (>120 s)**, and the free-tail continuity-seed
   clamp corrupted the directed tail.
2. *Bound only the FREE (non-knot) legal pls to the compass in the solver*
   (`PairVoiceInput.comp_pl_*`, `_voice_legal`) — cannot cause infeasibility, kept
   the keyboard byte-identical and consort seed 42 clean, BUT did **not** fix the
   frame-shifted seeds (duo 42 stayed 4) and still doubled compose time via
   escalation.

   **Root cause (the #0110 multi-frame tangle, now empirically pinned):** the
   emit-time `_anchor_pos_in_compass` RE-FRAMES the solver's pl space (it shifts
   the whole realised line by whole octaves AFTER the solve). A compass bound
   applied in the SOLVER'S base_pos frame therefore does not survive to the
   realised frame for any voice the seat shifts (the follower's `#0060` uncross,
   the per-rep drift). Bounding/ clamping in ONE of the ~5 register frames cannot
   make the realised line in-compass; the fix is the #0110 "ONE register
   authority" collapse (resolve each rep's base_pos ONCE against the scored
   compass; all downstream passes READ it; the emit seat becomes a no-op), which
   is a genuine staged refactor, NOT a one-go change. Both attempts are reverted;
   the episode files are byte-identical to master. **Next session: build the one
   register authority first (delete the emit re-frame), THEN the compass bound is
   trivially frame-correct.**

## Risks / invariants

- **Byte-identity guard is a determinism net, NOT a correctness net.** It will
  faithfully pin an unplayable brass .note as canonical once one is regenerated.
  So the detect side (Phase 2 step 1) MUST precede any brass genre. Every
  consort-changing step is Bob-ear-gated, not green-gated (the drain ruling:
  "same or better quality").
- **"Skeleton is authoritative" is a deliberate, documented invariant**, not an
  omission. Clamping it to the body can make an over-transposed skeleton entry
  infeasible (CP-SAT UNSAT) or pinched — the skeleton transposition itself may
  need to become capability-aware upstream, or the #0098 re-span/seat fallback
  must extend to episodes. This is the crux of Stage 2.
- **Snap-vs-decline for off-series raises is a TASTE decision (operator)**, not
  architecture; "any function that fixes things is illegal — fix at source": the
  solver must be ALLOWED only legal pitches, and infeasibility is an outcome to
  surface, not paper over.
- **Determinism (A005):** every new filter must be pure with deterministic
  iteration order, or the CP-SAT model snapshot trips even when the .note is
  unchanged. Guard surface = the 12-input .note guard + the 6 CP-SAT snapshots.
- **Do NOT touch:** the `forces is None` early-return no-op discipline
  (generate.py:94-95; `voice_compass`/`voice_planning_band` body-union,
  domain.py:184/203); the #0098 natural-first-then-re-span ordering (prevents the
  seed-42 parallels regression); the humanisation RNG boundary (past engraving).
- **Scope honesty:** no genre scores natural brass today, so the chromatic half
  is latent-defect remediation; the range half (Phase 1) fixes live defects
  (#0112/#0110, the CS hardcode) on the shipped consorts.

## Resolution (Phase 1 ranges, Stage 2-3, 2026-06-27)

Phase 1 (ranges) is COMPLETE for the episode path; the chromatic/brass half
(Phase 2) stays the documented seam. Stage 0 (port) and Stage 1 (CS rebind)
landed earlier (above); this records Stage 2-3.

**Stage 2.1 — capability bound at enumeration (D010 prevent).** A per-pl
membership filter (`solver_types.cap_filter_pls`) fed by the compass expressed in
the solver's base_pos pl-frame (`render_grids.capability_pl_bounds`) bounds every
free-note and soft-knot enumeration at ALL THREE sites and BOTH cost paths:
`solver_pair._voice_legal`, `solver_path._find_path`, `solver_pair._joint_legal_anchor`
(via `function_realisers._voice_skeleton`). The bound carries `playable_pitches`
(None in Phase 1) so a natural-brass gapped set is a drop-in with NO generator
interface change (the trumpet seam, proven by `tests/voice_capability_test.py` +
the gapped-set case in `tests/episode_capability_bound_test.py`).

**Stage 2.3 — one register authority.** `render_grids.seat_voice` resolves each
rep's whole-octave seat ONCE from its built knots against the compass (the
relocated `best_octave_shift_into_compass`), read by the solver bound and stored
as the opening octave; threaded through `render_repetition` and `render_free_tail`.
The post-solve emit seat (`episode_renderer._anchor_pos_in_compass`) is DELETED --
`_degrees_to_notes` reads the seated anchor directly. The bound is frame-correct
by construction (it shares base_pos), closing the #0110 multi-frame defect.

**Stage 3 / D008.** The emit-time block-seat is gone. The keyboard-era octave
correctors (`_octave_shift_if_needed`, `_uncrossed_opening_knots` + the #0066
surrender) are GATED to the keyboard (single body): on a consort the seat
authority owns register and they are skipped (their whole-octave seed shift drove
the #0110 dive); on the keyboard they are load-bearing (per-seed shifts the
whole-line seat cannot reproduce) and the wide compass absorbs them, so the
keyboard stays byte-identical. NOT deleted (against the original plan, ratified by
the adversarial design review): `_decouple_locked_knots` (#0017 is D004 planing
prevention, a different rule family -- deleting it re-opens #0095's seed-3331
parallels) and the `reg_off` realised-frame comparison (#0059 here is the
co-equal-voice spacing frame, NOT the dead octave-correction threading the plan
conflated it with; live tripwire `episode_solver_test.py:1061-1326`).

**Acceptance.** Recorder duo (invention) + consort (sinfonia), seeds 42/13/7/3331
-> ZERO out-of-compass notes at source (checker-DISABLED .note analysis: the
generator's guarantee, D010). With the checker disabled the output is still 100%
in-capability. Keyboard byte-identical across invention/sinfonia/full/minuet/
prelude/chaconne (the wide body-union makes the seat 0 and the bound inert ->
"identity when forces is None"). The prior knot-clamp's consort seed-7 hang does
not recur (no hard clamp). Falsifiable: `tests/episode_capability_bound_test.py`.

**Entry-path note (D014, not silent).** The entry/exposition/cadence/chordal
seats are NOT routed through the authority -- they seat the duo + consort cleanly
on every tested seed (0 entry/exposition range faults), so per phasea.md they are
left, said explicitly. The entry realisation gate's piece-wide-union voice_ranges
(`entry_planner.py`) WAS tightened to per-voice `Scoring.voice_compass()` so the
gate is a faithful backstop across seeds (keyboard no-op). `spell_lines` stays
instrument-blind (Phase 2 trumpet seam).

## Residual (Phase 2, latent — no genre scores brass)
Wire `harmonic_veto`/`leap_veto` into the checker (+ rejecting fixtures), fix the
`body_can_hold` `len<=1` short-circuit, fill `playable_pitches` from
`natural_harmonics`, and condition `spell_lines` raises on the set. The Stage-2.1
interface already admits the set; Phase 2 only changes the set constructor.
