---
id: 99
slug: bass-led-slow-line-thickens-mid-span
severity: low
scope: figuration/rhythm_budget
rules: [D005]
blocked_by: [72]
disposition: open
---

# The bass-led slow line thickens in the middle of long trading spans

## Origin (figure-trading build, #0072, 2026-06-25)

While building figure-trading (#0072), the bass-led span's SLOW upper line is
the figure's rhythmic complement, kept moving by a small period-3 oscillation of
its complement band (`rhythm_budget.bass_note_band` / `choose_bass_rhythm`,
`variety_index`). It never out-attacks the figure, never chatters, never crosses
(the voice-density check is clean). But in the MIDDLE of a long bass-led span the
slow line's attack count climbs close to the figure's, narrowing the fast/slow
contrast that is the whole point of the trade.

## Repro

`compose(brief_dict={"genre":"prelude","seed":3331,"home_key":"C",
"figure_trading":True}, total_bars=34)`, the bass-led span bars 13-24. Per-bar
(slow v0 / figure v1) attack counts:

```
bar 13: 5 / 8     bar 18: 5 / 9     bar 23: 4 / 11
bar 14: 8 / 8     bar 19: 4 / 10    bar 24: 1 / 11
bar 15: 9 / 9     bar 20: 3 / 10
bar 16: 8 / 9     bar 21: 5 / 10
bar 17: 7 / 9     bar 22: 9 / 10
```

The conversation is crisp at the span edges (bar 13 = 5 vs 8; bars 19-24 thin to
1-5 vs 10-11) but muddy mid-span (bars 14-16, 22 the slow line touches 8-9
attacks against the figure's 8-10). The slow line stays ≤ the figure and always
holds a longer note, so it never chatters — but the perceptual gap is thin where
it should be widest (the singing line should breathe under the running bass, not
nearly match its pace).

## Direction

The slow line's density is `total - figure_count + tension` plus the trade
oscillation. When the figure count is high (mid-span peak) the complement floors
near the figure. The slow line should follow its OWN arc — a melodic line that
breathes independently, sparser at the figure's busiest — rather than tracking
the figure's inverse so closely that a busy figure drags the slow line up with
it. Size the slow line's count from the section arc (a melody contour, D005), capped
well below the figure's, not purely as the figure's arithmetic complement.

Blocked on the #0072 operator ear verdict: if the operator finds the mid-span
density acceptable by ear, this is a wontfix; if the contrast reads thin, this is
the tuning. Do not pre-tune before the audition.
