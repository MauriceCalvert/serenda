---
id: 0018
slug: register-apex-breaches-tessitura
severity: high
disposition: open
scope: planner/arc_planner.py, exordium/exordium_writer.py, planner/entry_planner.py
rules: [L003, S001]
blocked_by: []
---

# Climax registers breach the instrument's usable tessitura

## Repro

Fourth listening 2026-06-11, output/v1_3:

- invention_C_13 bar 4 beat 4: G6 = MIDI 91, ABOVE the instrument
  maximum 89 -- the piece's [error] range fault. The counter-line
  over the answer escapes upward (the v1-era #0008 class 1:
  exordium_writer._find_safe_octave weights collision 1000 /
  crossing 500 far above ceiling excess 50/st).
- invention_C_7 bars 24-25: the stretto lead rides C6-D6-F6, F6 =
  MIDI 89 exactly at the instrument limit (no fault, but
  operator-flagged out of tessitura). Source: arc register apex =
  80th percentile of the rh range (~82) plus the line's contour
  peaking above its anchor.

## Cause

Two mechanisms, one theme: the planner treats the instrument's
absolute compass as the budget. Bach's keyboard tessitura tops out
around D6 and the era's harpsichords at c'''-d'''; lines that camp
at E6-G6 read as squeaking regardless of legality. (a) The
exordium's octave picker can pay a 24-semitone ceiling excess to
dodge a collision; (b) arc_planner's apex percentile (0.8) of the
FULL rh range plus contour overshoot sends climax leads to the
instrument's last few keys.

## Proposed resolution (for ratification)

Add a TESSITURA ceiling to the instrument data (harpsichord.yaml:
sounding range stays the hard limit, tessitura_high ~ 86/D6 the
planning ceiling): arc apexes computed against tessitura, the
exordium picker's ceiling-excess cost measured from tessitura with
a weight that can actually win against collision avoidance, and the
range check keeps the hard limit (91 stays an error).