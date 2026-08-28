---
id: 336
slug: register-costs-fabricated-nonroot-candidate
severity: medium
disposition: open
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
