---
id: 42
slug: episode-free-tail-rhythmically-dead-crotchets
severity: medium
scope: episode/figuration
rules: [D005]
blocked_by: []
disposition: open
---

# An episode's free tail over static harmony is rhythmically dead — a bare crotchet skeleton

## Repro

```
python tools/compose_cli.py briefs/v1_freude_c.yaml --seed 42 --out output/x
```

Read `output/x/invention_C_42.note`, bars 11–14 (onsets 10.0–13.75 in
whole-note units, 4/4):

- Bars 12, 13, and 14 are **every-beat crotchets in both voices**
  simultaneously — homorhythmic block motion, no rhythmic
  differentiation between the hands and no sub-beat motion. Bar 11 has a
  single pair of quavers; the rest is `duration=0.25` throughout.
- The same piece's bars 7–10 are alive (quaver diminutions: arpeggios,
  filled thirds, neighbour figures — see the `Phase F` trace lines).

The dead span is the tail of `Episode bars 7-13 C -> C`; bar 14 is the
bare opening beat of `Episode bars 14-18 Am -> Am`.

## Root cause

Two compounding facts, both in the episode figuration path:

1. **Diminution only fills gaps between sparse knots.**
   `figure_select.py:245` — `figure_targets_for_voice` walks consecutive
   skeleton knots and, for each pair, `if gap_len < 3: continue`. A
   figure is drawn only when ≥3 grid positions separate two knots (a gap
   to diminish). In the free tail the skeleton carries a **knot on every
   beat**, so every gap is length 2 and no figure is ever placed — the
   crotchet skeleton passes through untouched.

2. **Static harmony gives the skeleton nothing to move through.** The
   trace shows bars 11–13 are `C IV PD` for three consecutive bars (a
   pre-cadential subdominant prolongation into the demoted HC at bar 13).
   Bars 7–10, by contrast, change chord each bar (I, ii, iii, V), so the
   sequenced statement moves and opens gaps. Over the static IV the knots
   repeat chord tones beat-by-beat — dense and motionless.

The cadence-zone gate (`figure_select.py:254,274`:
`in_cadence_zone and not fig.cadential_safe → continue`) further
suppresses any figure that might otherwise apply as the tail approaches
bar 13, so even an incidental gap would stay bare.

Net: the episode free tail (`episode_renderer.py` §13, the
`target_pitch_level` free passage, ~line 2216) is generated as a
beat-dense chord-tone skeleton, and the diminution engine — which only
*fills gaps* — has no gaps to work with. The result is rhythmically
dead (D005: rhythmic patterns should be computed to fill the span, not
left as the raw skeleton when the harmony is static).

## Direction (not yet decided)

Either thin the free-tail skeleton (place knots sparsely so the existing
diminution engine has gaps of ≥3 to fill), or give the figuration a
"static-harmony" mode that animates a prolonged single chord (broken-
chord / repeated-figure rhythm) instead of only connecting distinct
knots. The first reuses the engine; the second adds vocabulary. Decide
before implementing, and keep the cadence-zone gate honest (the final
approach to a real cadence may legitimately simplify).
