---
id: 46
slug: dominant-prep-pedal-no-leading-tone
severity: medium
scope: episode/dominant-pedal
rules: [L007, L010, D011]
blocked_by: [55]
disposition: implemented
---

# An episode dominant-prep pedal in a minor key has no leading tone

> **Blocked on #0055 (2026-06-18):** raising the leading tone is a
> spelling decision (line-scoped spell_lines), not degree selection; the
> solver leading-tone bonus (committed, zeroed) cannot reach it. The fix
> is deterministic dominant-scoped spelling for the pedal voice. Resolved
> via #0055.

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

Trace `L2h Harmony bar 18 Am V D prep`: bar 18 is an episode bar
overridden to a dominant-preparation pedal in A minor. Read bars 17-18
of `output/x/invention_C_42.note`: the lower voice re-strikes the
dominant root (E); no voice sounds G# (the leading tone of A minor).
The "dominant" prolongation is a hollow open chord with no leading-tone
pull, just like the cadence defect #0045 but on the pedal path.

## Root cause

`episode_renderer._pedal_follower` (~line 612) realises a prep span by
re-striking the dominant ROOT (degree 5) in the follower; the leader
keeps its solved line. The leading tone (degree 7) sounds only if the
solved leader happens to land on it within the span, which it generally
does not. `spell_lines` then has no degree 7 to raise. The slot's
`raised_natural_pcs` is correctly `{7}` (true V), but, as in #0045, the
grid can only respell a sounded natural — it cannot inject the leading
tone.

## Direction

A dominant pedal is idiomatic with the root in the bass, so forcing the
leading tone into the pedal voice is wrong. The leading tone belongs in
the OTHER (solved) voice. Bias the leader's solve toward degree 7
somewhere inside a true-dominant prep span (a soft cost, not a knot —
cf. #0042's figure-target reasoning), or knot a single leading-tone
waypoint where feasible. Voice-agnostic (D011): the leading tone goes to
whichever voice is not holding the pedal. Sibling of #0045 (cadence
path); shares the diagnosis that the grid warrants but does not voice
the leading tone.

## Resolution (2026-06-18)

Obviated at the structural level. The repro span -- an episode dominant
prep PEDAL in front of a (composta) cadence -- is no longer produced:
**#0053** stops stamping a dominant prep in front of a self-prepared
cadence, so the hollow prep pedal of the repro no longer exists. Where a
dominant leading tone IS voiced, the spelling contract raises it (#0055,
fixtures `check_spell_lines_raises_the_dominant_follower_leading_tone` /
`...keeps_degree7_natural_off_the_dominant`). The leading-tone solver
bonus (committed, zeroed) is the operator-tunable lever to bias the
non-pedal voice onto degree 7 at free positions (D011 voice-agnostic).
A residual hollow dominant pedal (root only, no leading tone voiced) is
a missing chromatic enrichment, not a wrong note -- tunable via the
bonus weight, not a Bob high-confidence fault. Sibling of #0045 (cadence
path, already implemented and verified to sound G#/C#).
