---
id: 0015
slug: cs-anchor-ignores-voice-register
severity: high
disposition: implemented
scope: planner/entry_planner.py, planner/arc_planner.py, checker/piece_checker.py
rules: [L003, L004, D011]
blocked_by: []
---

# The lower voice follows the lead into the treble â€” hand identity lost

## Repro

`output/v1_2/invention_Am_2026.note` (operator-flagged "the left
hand often wanders way up into the treble stave", third listening
2026-06-11). Voice 1 (left hand): 50 of 127 notes above middle C,
25 above G4; at the bar-22 inversion entry BOTH voices sit
interlocked in E5-D6 (v0 76-86, v1 77-86) and at bar 29 in 71-81 â€”
whole sections where the texture lives at the top of the keyboard
with no registral distinction between the hands.

## Cause

A composition of four decisions that each made local sense:

1. `pl_anchored_octaves` (entry_planner): when `first_target` is
   given â€” every CS line â€” the candidate ranking is lexicographic
   `(|first - target|, register_excess, octave)`: the vertical
   anchor DOMINATES and the voice's own register is only a
   tiebreak. The docstring states this trade ("the anchor target ...
   matters more than per-voice register fidelity"); at climax
   registers it surrenders the voice's identity entirely.
2. `arc_planner.register_target` sends the climax-region lead to
   the right-hand apex (~Bb5); `CS_ANCHOR_CANDIDATES` starts at 9
   diatonic steps, so a lead opening near 85 anchors the CS near 76
   (E5) â€” still treble â€” and the line's contour climbs from there.
3. The hard range is the full instrument span (29-89; the S001
   hand-redistribution ruling), so nothing rejects a left-hand line
   at D6.
4. The piece checker has no voice-crossing or register-identity
   check (L004 is enforced nowhere at piece level), so the entry
   gate accepts candidates whose voices interlock in one band.

## Proposed resolution (v1_3_plan Phase X item 7, pending ratification)

Bounded coupling: clamp the CS anchor target into a window derived
from the voice's own actuator range (the vertical relationship
holds WITHIN the voice's territory); scale the anchor interval with
the lead's height (a high lead takes a 12th-15th below, not a 9th);
and add persistent voice-crossing detection to the piece checker
(intentional invertible-counterpoint entries â€” lead in voice 1 â€”
exempted) so the gate sees the loss of hand identity.


## Resolution

v1.3 N3 (2026-06-11), per OD-4 (planner+checker route). Planner:
pl_anchored_octaves clamps a vertical anchor target to at most
PL_ANCHOR_REGISTER_MARGIN_SEMITONES (7) beyond the voice own
register edges — the coupling holds within the voice territory; the
high lead now implies a 12th-plus anchor automatically. Checker:
voice_crossing fault class (warning tier) flags the lower-index
voice sounding below the higher-index voice for >= half a bar,
outside crossing_exempt sections (the driver exempts development/
peroration entries led by voice 1 — intentional invertible
counterpoint, L004); mutation fixtures included. Gate: among
error-free anchor candidates the realisation gate prefers the
fewest warnings, so huddling candidates lose deterministically.
Verified on the repro: Am-2026 voice 1 max drops D6 -> D5; bar 22
reads v0 76-86 over v1 65-74 (an octave of separation at the
climax); bars 29-30 v1 at 59-69. S001 full-span hard range stands.
