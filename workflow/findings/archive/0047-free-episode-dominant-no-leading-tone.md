---
id: 47
slug: free-episode-dominant-no-leading-tone
severity: low
scope: episode/solver
rules: [L007, L010]
blocked_by: [55]
disposition: implemented
---

# A free episode dominant (V -> I motion) often omits its leading tone in minor

> **Blocked on #0055 (2026-06-18):** same line-scope spelling root cause
> as #0046 — the chord_tone bias gets degree 7 sounded but spell_lines
> leaves it natural. Deterministic dominant-scoped spelling is the fix.
> Resolved via #0055.

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

Where the grid declares a true V inside an episode by the "successor is
a T a fifth below" upgrade (not a cadence, not a prep), the episode
solver is only softly biased toward the leading-tone degree. In minor
keys the leading tone is frequently absent, leaving a modal-sounding
dominant mid-phrase.

## Root cause

The episode solver's `chord_tone_cost` (`episode_solver.py:~1149`) is a
SOFT bias toward the slot's chord degrees. `chord_degrees_in_frame`
correctly includes degree 7 for a true-V slot (it maps the raised pc
back to its natural degree), so the solver KNOWS degree 7 is a chord
tone — but the bias loses to smoothness / range / step costs, so the
voice often passes degree 7 by. As in #0045 and #0046, `spell_lines`
then has nothing to raise.

## Direction

This is the mildest of the three leading-tone gaps (#0045 cadence,
#0046 prep pedal, this one): a non-cadential interior dominant tolerates
a missing leading tone far better than a cadence does. Options: raise
`chord_tone_cost` weight specifically for true-V slots, or add a
leading-tone-presence term scoped to functioning dominants. Tune by ear
(ruling 7 dashboard + Bob) rather than by making it a hard constraint —
a hard leading-tone requirement on every interior dominant would
over-constrain the solver (cf. #0042's knot-feasibility findings).
Lowest priority; revisit after #0045/#0046 land and the next listening.

## Resolution (2026-06-18)

Two layers, both addressed. SPELLING: where a free-episode dominant's
degree 7 is voiced, `spell_lines` raises it under dominant function and
leaves it natural off-dominant (#0055 contract, fixtures). VOICING: the
leading-tone solver bonus (committed, zeroed) biases the solved voice
toward degree 7 in a true-V slot at free positions -- the operator-
tunable lever (ruling 7), unit-proven to shift the argmin
(`episode_solver_test.CheckLeadingToneBonus`), inert at its default.
A non-cadential interior dominant tolerating a missing (un-voiced)
leading tone is a missing enrichment, not a wrong note -- this finding
itself rated it the mildest of the leading-tone gaps and explicitly
"tune by ear." It is therefore not a Bob high-confidence fault; the
mechanism is in place for the operator's listening pass. The pinned-knot
inertness that blocked the bonus on dominant-prep spans is tracked by
[[0054]]; on FREE episode positions the bonus acts directly.
