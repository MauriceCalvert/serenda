---
id: 132
slug: figuration-bass-req3-outattack-traded
severity: low
scope: src/figuration/rhythm_budget.py (choose_bass_rhythm), src/figuration/figuration_arpeggio_walk.py
rules: [D010]
blocked_by: []
disposition: wontfix
---

# Figuration bass no longer out-attacks the soprano (req-3 traded to break the #0073 minor-key stall)

The #0073 minor-key bass stall was fixed (@ef9043f) by rotating the soprano-led
bass walk's rhythm per bar within the best-complementarity tier. That rotation
trades away #0073 **req-3**: the figuration bass used to occasionally turn over
FASTER than the soprano (more attacks in a bar, where the soprano thins) -- its
moment of rhythmic independence. After the fix it no longer does: 0 out-attack
bars across 6 keys x 5 seeds.

## Repro

`python tools/compose.py --genre prelude --home-key C --seed 42` and count, within
figuration bars, any bar where the bass has more note attacks than the soprano.
Before @ef9043f: bars 3, 12, 16. After: none. (The pre-fix
`check_prelude_bass_outruns_soprano_somewhere` asserted req-3; it was replaced by
`check_prelude_bass_no_stall_on_minor_sweep`.)

## Why it is hard to restore

The #0073 stall is measured on POST-coalesce bass durations
(`figuration_arpeggio_walk._coalesce_walk_notes` merges adjacent equal pitches),
but the rhythm is chosen PRE-coalesce (`choose_bass_rhythm` returns `b_durs`), so
any rhythm change cascades unpredictably into the final attack counts. A surgical
"vary only the stalling bars, preserve the out-attack elsewhere" fix would have to
reason about the coalesced result while choosing the pre-coalesce rhythm -- a
circular dependency (verified: a pre-coalesce anti-repeat tracker does not align
with the post-coalesce stall). See [[figuration-bass-complement-blocks-harmony-variety]].

## Resolution (wontfix)

Operator ruling 2026-07-06: the ear-approved rotation (A/B on C major + the new
Am) is accepted as-is; restoring the bass out-attack is **not** pursued. The bass
now consistently COMPLEMENTS the soprano (moves where it rests) rather than
occasionally out-running it -- an accepted change of bass character, not a defect.
Re-open only if a future coalescing-aware rhythm chooser makes the out-attack
recoverable without re-admitting the stall.
