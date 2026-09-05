---
id: 336
slug: register-costs-fabricated-nonroot-candidate
severity: medium
disposition: implemented
scope: planner.register_script_costs
rules: [L021, L030]
blocked_by: []
---

## Problem

`voice_candidates` (`src/planner/register_script_costs.py:58-59`): when
`register.skeleton.octave_seats` returns empty — possible by construction, since
`skeleton.py:96-106` filters octaves by compass fit and `_find_octave` documents "None if no
octave fits" — the code fabricates a single candidate `= clamped round(home_centre)`, which is
generally NOT a chord-root octave. This breaks:

1. the field's own contract — `DPSpan.candidates: "voice -> ordered seat candidates (root MIDI)"`
   (`register_script_costs.py:38`);
2. SPEC §4.4 / §13.7 item 1 — per-bar candidates come from the bar's actual chord root, so the
   render seats a zero-distance winner;
3. the campaign's refusal architecture — infeasibility is owned by the ladder and its named L030
   refusal (§4.4b rung 5), never papered over upstream. A fabricated non-root seat is L021's
   forbidden silent degradation: the DP would happily anchor the walk on a pitch that is not the
   chord root, and nothing downstream would know.

Found by the 2026-08-28 multi-agent adversarial review (0db021cf..8b42434c); reported
independently by two reviewers (solver + laws dimensions) and CONFIRMED by an adversarial
verifier.

## Repro

Structural: call `voice_candidates` for a (root, window) pair whose `octave_seats` is empty
(a root whose every octave falls outside the compass-fit filter). On the Bb 1-24 battery this
never fires (every bar had a feasible root octave) — the defect is latent, not behavioural today.

## Coverage

No test drives the empty-`octave_seats` branch (it exists only as the silent fallback).

## Impact

Latent. Live the first time a frame/compass combination produces a root with no seatable octave
— the walk then anchors on a non-root seat with zero diagnostic, and the plan "proves" clean
against a fabricated candidate.

## Fix sketch

Replace the fallback with an assert that throws naming voice, bar, root degree, and the window
that emptied the seats, so the case surfaces at source (L021) and the L030 refusal (or a
deliberate ladder rung) can own it. Ship the must-reject fixture (E007).

## Riders (same module, drain in the fixing session)

- L002 duplications in `register_script_costs.py`: `_STEPS_PER_OCTAVE`, the `(0, 127)` sentinel,
  and `ORNAMENT_HEADROOM_ST` — whose constant-side comment claims `ornament_realise`'s emission
  site reads it, but that site was never rewired to the promoted constant.

## Resolution

The `or (min(max(round(home_centre), sounding_low), sounding_high),)` fallback in
`voice_candidates` is replaced by an `assert seats`: an empty `octave_seats` now THROWS naming the
voice, root degree, frame key, reach, and the seat window that emptied -- infeasibility is owned by
the L030 ladder refusal (or a deliberate rung), never papered over with a fabricated non-root
candidate. `candidates` is now unconditionally the seat roots.

**Latency confirmed:** eight preludes ({C,Bb,G,D} x seeds {1000,1001}) compose with the throw never
firing; the prelude seed-1000 compose is byte-identical (22 bars / 208 notes / 0 errors). The branch
is latent on real data, exactly as the finding predicted.

**Fixture (E007):** `register_dp_test.check_voice_candidates_throws_when_no_root_octave_seats` --
a reach far wider than any octave empties `octave_seats` and the call throws.

**L002 riders drained (in-mechanism):**
- `_STEPS_PER_OCTAVE` (a private 7 duplicating the canonical `DIATONIC_DEGREE_COUNT`) is deleted;
  `_reach_semitones` reads `DIATONIC_DEGREE_COUNT`.
- `ORNAMENT_HEADROOM_ST`: the emission site `output.ornament_realise._upper_auxiliary` now bounds
  its assert `1 <= step <= ORNAMENT_HEADROOM_ST` (it hardcoded `2`); the constant's comment is
  corrected to say both the reserve and the emission read the one value.

**L002 rider deferred (cross-subsystem, workflow/todo.md):** the `(0, 127)` full-MIDI-range sentinel
inlined in `register_driver_step.py:88`, `certify.py:53`, and `subject_dcp_statement_gate.py:31` --
a shared-constant promotion (`FULL_MIDI_RANGE`) touching counterpoint certification, beyond this
DP-costs finding's natural reach.
