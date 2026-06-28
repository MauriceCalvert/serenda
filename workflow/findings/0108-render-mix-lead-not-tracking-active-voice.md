---
id: 108
slug: render-mix-lead-not-tracking-active-voice
severity: medium
scope: src/mix/resolve (lead timeline / function_schedule), docs/Tier4_Specs/render_mix.md
rules: [A003]
blocked_by: []
disposition: implemented
---

# The render-mix lead foregrounds the function-lead even when another voice carries the active material

## Repro / evidence

`sinfonia` C major, seed 42, gm_soundfont/sine render. The lead timeline
(`function_schedule × phrase_grid`) puts the foreground (CC7 = 127, 0 dB; the
others ducked to −5 dB) on the **function-lead** voice. In the development
that voice is often NOT the one carrying the active line:

```
bar | LEAD  | flute | oboe | bassoon | busiest
 14 | flute |   8   |  9   |   5     | oboe   <- lead != busiest
 15 | flute |   4   |  6   |   4     | oboe
 16 | flute |   4   |  7   |   6     | oboe
 17 | flute |   5   |  9   |   9     | oboe
 18 | flute |   7   |  9   |   8     | oboe
 21 | flute |   7   |  7   |   4     | (tie)
 22 | flute |   3   |  5   |   4     | oboe
 23 | flute |   5   |  8   |   6     | oboe
```

The flute holds the lead (its subject/function role) through 14-18 and 21-23
while the oboe is consistently the busier, more active line — so the duck
points the foreground at the *quieter* voice and ducks the one the ear
follows. Operator ear (2026-06-27): "soprano is lead but alto is busy."

This is kin to [[0105-subject-statement-rides-beside-not-over-the-function-lead]]
(#0105 was a subject statement not winning the foreground); here the
function-lead wins the foreground but is not the perceptually-leading voice in
a busy episode. The shared root: the lead timeline tracks the *function role*,
not where the musical motion actually is.

**Not caused by the clarinet -> oboe d'amore swap.** The old clarinet version
has the identical lead assignment and per-voice counts in these bars.

## What a fix requires

The lead timeline (A003, data-driven) needs to weigh *activity / melodic
motion*, not function role alone, when choosing the foreground in episodic
spans — or distinguish subject-bearing bars (function-lead leads) from
episodic bars (the active figuration leads). The exact rule is a render_mix
spec question; any change shows up in the lead timeline and must be
ear-checked, since who-leads is a listening decision the score does not settle.

## Notes

Couples with [[0107-joint3-development-over-dense]] — the over-dense texture
makes this wrong-voice lead far more audible. Address density first or
together; fixing the lead alone leaves the mud.

## Resolution

Implemented 2026-06-28 by the 3-voice excision (branch `s/excise-3voice`,
Stage 4). The contrapuntal `function_schedule` is removed; `mix/resolve.lead_timeline`
now foregrounds the **most-recent subject ENTRY per phrase** (voice 0 for a
subject-free genre) instead of the function-lead — the duck tracks whoever last
took the subject, the active material, which is exactly what this finding asked
for. The subject-statement exemption (`entry_lead_intervals`) is unchanged.
`render_mix_resolve_test` was rewritten onto the entry-based timeline; the duo
`.mid` foreground changes accordingly (operator audition pending before merge).
