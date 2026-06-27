---
id: 110
slug: episode-line-excursions-not-compass-scaled
severity: medium
scope: episode/solver+renderer
rules: [D010, A006, A007, L017, L025]
blocked_by: []
disposition: implemented
---

# Episode line excursions are not scaled to the voice's instrument compass

## Origin (lab recorder duo on an invention, 2026-06-27)

After #0112 unblocked the octave assignment, composing an invention on the
two-voice recorder duo (`baroque_recorder_duo`: recorder_alto `[65,88]` +
recorder_bass `[53,76]`) composes but emits **range faults**: the lower voice
sounds pitches outside its instrument.

## Repro

`compose({"genre": "invention", "affect": "Freude", "seed": 42,
"ensemble": "baroque_recorder_duo"})` (lab RUN #2, `invention_C_42`). Voice 1
(recorder_bass `[53,76]`, a 23-semitone compass):

- realised span **27 semitones** (MIDI 50..77) — wider than the whole instrument;
- bars 10-11 the line dives `…65, 64, 60, 50, 52 | 53, 52, 53, 55, 57, 59, 60…`
  (D3 = 50 is 3 below the F3 floor);
- bar 17 reaches `77` (1 above the E5 ceiling).

Checker faults: `range … pitch 50 outside [53, 76]` (×2 plus 52, 77).

## Root cause

Two layers; the second is the real defect.

**1. Renderer can only translate, not reshape (the symptom).**
`episode_renderer._degrees_to_notes` seats each rendered line by
`_anchor_pos_in_compass` -> `best_octave_shift_into_compass`, which picks the
**whole-octave** shift minimising the line's total breach of the voice compass.
Whole-octave steps preserve diatonic spelling (correct), but they only
*translate* the line. On a keyboard (~60-semitone single-body compass) the slack
(compass minus line width) far exceeds 12, so a zero/near shift always fits and
the corpus is byte-identical. On a 23-semitone recorder the slack is *under* an
octave, so frequently **no** multiple-of-12 shift lands wholly in range (for the
bar-10 segment the in-range continuous shifts are +3..+11 semitones — none a
multiple of 12), and a residual 1-3 semitone breach is unavoidable by octave
shifting. `best_octave_shift_into_compass`'s own comment even *assumes* "a line
never exceeds the instrument's compass in octaves" — that assumption is what a
narrow consort violates.

**2. The episode solver sizes excursions for a keyboard, not the bound voice
(the root cause).** The line's melodic excursions — leap sizes, contour range,
run lengths — come from global limits in `data/episode/solver_config.yaml`
(`step_costs`, `max_run`, `contour_cost_per_step`, the spacing band, …), tuned
for the wide keyboard register. The #0079 work made the register **anchor**
per-voice (`Scoring.voice_planning_band` / `voice_compass`), but the **excursion
magnitude** was never conditioned on the instrument. So an episode line written
for a voice bound to a 23-semitone recorder still gets a keyboard-scale contour
(here a 10-semitone descending dive), which no seating can rescue. This violates
D010 (generators prevent; the range fault is only the guard detecting it) and
A006 (the line should reach the bound instrument's compass through the data
model). It is not duo-specific: any consort whose compass is narrower than a
natural episode line is exposed — latent on the three-voice sinfonia recorder
consort too, for a seed whose episode line runs wide.

## Direction (not yet built — operator asked for analysis, not a fix)

Make episode line **generation** compass-aware at source (D010): bound the
solver's excursion/leap/run limits and the line's realised diatonic span to the
narrower of the keyboard default and the bound voice's compass
(`Scoring.voice_compass` / `voice_planning_band`, already per-voice from #0079),
so a recorder voice is written a line that fits its instrument with margin. The
existing whole-octave seating then suffices. Keyboard genres are unaffected (the
wide compass never binds the new limit) and must stay byte-identical (guard).

A pure renderer-side clamp (e.g. per-note octave folding, or non-octave
transposition) is the wrong layer: it is a downstream fix (D008) that would
mangle the contour and the diatonic spelling. The line must be *born* inside the
compass, not folded into it afterwards.

Do not pre-build before the operator's steer: the magnitude of the excursion
clamp is ear-gated (too tight makes a consort line dull; too loose keeps the
breach), and whether the duo's alto+bass pairing is even wanted is itself an
open taste question (the invention's two equal voices span wider than alto+bass
recorders cover).

## Architecture audit (9-agent adversarial review, 2026-06-27)

The operator suspected the "transposed skeleton knots / moving knots" machinery
was a smell. Three independent architects (downstream-fixing, single-source-of-
truth, and coordinate-frame lenses) returned **mixed, high confidence**, and
converged: the *transposition* is sound, the *register-correction lattice* is
the smell. This finding is one symptom of that lattice.

**Not the smell — the transposition.** An episode is a Baroque diatonic
sequence; moving the skeleton by `transposition_interval*r + pl_offset` per rep
is the defining gesture, decided once from the key journey (`transposition_for`,
episode_planner.py:116-129), accumulated in section_builder.py:172-173, capped at
source (`EPISODE_DRIFT_CAP_DIATONIC`), and — decisively — the IDENTICAL formula
drives the harmonic grid's slot roots (harmonic_planner.py:582-583), so harmony
and voices sequence in lockstep. D005 done right.

**The rat — three intertwined faults.**

1. **No single source of truth for register (A007/L017).** NINE independent
   sites decide or adjust a voice octave/register: `_compute_register`,
   `_assign_octaves`, the `opening_octave` store, `_pl_range_and_octave` (re-
   anchor), the per-rep drift, `_octave_shift_if_needed`,
   `_uncrossed_opening_knots`, the emit-time `_anchor_pos_in_compass`, and the
   `subject_generator` compass clamp (#0098, the only one at the correct layer).
   The realised octave is the running SUM of one planner decision plus four
   downstream corrections, knowable only at emit. Smoking gun of split
   ownership: `_pl_range_and_octave`'s chosen octave is DISCARDED for the outer
   voices (render_grids.py:336) but TRUSTED for the middle voice
   (render_middle.py:191) — one function, two contradictory owners.

2. **The compass is advisory, not authoritative.** `_pl_range_and_octave`
   computes a compass-fit pl band (render_grids.py:305-306), then EVERY solver
   boundary overrides it with `min/max(pl_low/high, knot_pls)` — comment "the
   skeleton is authoritative" (solver_pair.py:221-225; solver_path.py:902-905;
   function_realisers.py:484-487) — re-admitting exactly the drifted, off-compass
   knots the band excluded. The solve runs on a deliberately un-clamped domain.

3. **Wrong coordinate frame.** Drift is composed in non-octave diatonic steps
   (`pl + diatonic_steps`), but the only register repair is whole-octave
   (`best_octave_shift_into_compass` `12*shift`; `_octave_shift_if_needed` ±7).
   A −4 (fifth) drift leaves residue 3 mod 7 that no octave shift cancels, and a
   block shift corrects OFFSET but never SPAN — so the 27-st line cannot seat in
   the 23-st recorder_bass compass by construction.

The "moving knots" the operator smelled is the visible symptom: the per-rep
`_uncrossed_opening_knots` (±7/±14), `_octave_shift_if_needed`, the #0017
re-derive-then-thin (`_decouple_locked_knots`), and the #0066 "accept the soft
crossing over an off-instrument note" surrender are a detect-then-repair cascade
(the D010 inversion — guards repairing what generators should prevent) that
structurally CANNOT succeed, because it repairs a sub-octave/span problem with
octave-grained moves. #0095 already proved the #0017 layer is leaky (it needed
two further backstops).

## Canonical direction (supersedes the generation-only direction above)

The three judges agree on the fix, and #0098 is the precedent — it fixed THIS
EXACT CLASS one layer up (subject span wider than a narrow consort compass) at
GENERATION, by binding the span to the tightest scored voice. Lift that to the
episode-rep layer:

- **One register authority.** Resolve each rep's `base_pos`/`opening_octave`
  ONCE, from the DRIFTED line against the scored voice compass
  (`Scoring.voice_compass` / `voice_planning_band`, A006), anchored for cross-rep
  continuity (#0015/#0023). All downstream passes READ it; none re-decide. This
  deletes `_uncrossed_opening_knots` (#0060), the `reg_off` threading (#0059),
  `_octave_shift_if_needed`, and collapses the emit-time block seat to a read.
- **Make the compass authoritative.** Stop the knot-pl widening from re-admitting
  off-compass knots; clamp the knots into the compass-fit band before the solve,
  so an off-instrument line is infeasible by construction (D010 prevent). Honour
  the "skeleton is authoritative" diagnostic intent (D015 — the skeleton must
  render) by SEATING the skeleton in-compass, not by letting it drag the line
  off.
- **Bound SPAN at the sequence-planning layer**, not just placement (the #0110
  half) — the direct analogue of `generate._compass_span_budget`.
- **Treat the #0017 contour-lock at extraction** (D004 — emit an independent
  lower line), not by post-hoc knot re-derivation.

**Byte-identity is the binding constraint and is achievable** the #0098 way: a
keyboard's wide single-body compass makes every register pass a no-op today, so
the consolidation must reduce to the identity transform when `forces is None`.
Guard with BOTH the engraved-.note guard AND the CP-SAT model snapshot
(`SERENDA_MODEL_SNAPSHOT=1`). Consort goldens (sinfonia) will change → ear gate
(Bob "same or better"). Rep-seam octave continuity is a genuine refactor cost,
not a one-line change — this is a staged refactor, scoped separately from the
duo/taste question.

## Resolution (Phase alpha / #0111 Stage 2-3, 2026-06-27)

Closed as a symptom of #0111: the episode line is now BORN inside the carrying
voice's compass (D010 prevent), so the whole-octave excursion the renderer could
not reseat no longer occurs.

**What landed (`src/episode/`):**
- `render_grids.capability_pl_bounds(base_pos, capability, root_pc, scale)` and
  `cap_filter_pls` (`solver_types`) express the voice compass in the solver's own
  base_pos pl-frame and FILTER every free-note + soft-knot enumeration to it, at
  all THREE enumeration sites (`solver_pair._voice_legal`, `solver_path._find_path`,
  `solver_pair._joint_legal_anchor` via `function_realisers`) and both cost paths
  (the two-cost-path trap). An out-of-compass figure is never enumerated.
- `render_grids.seat_voice` is the ONE register authority (Stage 2.3): it seats a
  rep's knots into compass by a single whole-octave shift (the relocated
  `best_octave_shift_into_compass`), decided pre-solve, read by the solver bound
  AND the stored opening octave. The emit-time `_anchor_pos_in_compass` block-seat
  is DELETED -- realisation reads the seated anchor (`base_pos = open_oct*7 +
  (open_deg-1)`). Threaded through `render_repetition` and `render_free_tail`.
- The coordinate-frame defect (band computed in one octave, realised in another)
  is gone: the bound and the realisation share `base_pos` by construction.

**Acceptance proven:** recorder duo (invention) + recorder consort (sinfonia),
seeds 42/13/7/3331 -> ZERO out-of-compass notes (direct .note analysis, checker
DISABLED -> the generator's guarantee, D010). The prior knot-clamp's seed-7
consort hang does not recur (no hard clamp; the bound + seat cannot go infeasible
that way). Keyboard byte-identical across invention/sinfonia/full/minuet/prelude/
chaconne (the wide body-union makes the seat a 0 shift and the bound inert ->
"reduce to identity when forces is None"). Falsifiable fixture:
`tests/episode_capability_bound_test.py` (an unbounded solve breaches; the bounded
solve emits zero out-of-compass pls).

**Scoped residual (documented, not silent):** the keyboard-era octave correctors
`_octave_shift_if_needed` and `_uncrossed_opening_knots` are KEPT but gated to the
keyboard (single body) -- they do per-seed octave shifts the whole-line seat
cannot reproduce and are load-bearing for keyboard byte-identity; on a consort
they are skipped (the seat authority owns register). `_decouple_locked_knots`
(#0017, D004 planing prevention, distinct from the register lattice) and the
`reg_off` realised-frame comparison (#0059, the co-equal-voice spacing frame, not
the dead octave-correction threading) are KEPT. Their full removal needs the
remaining keyboard-frame consolidation and is a separate item.
