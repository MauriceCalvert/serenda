## 2026-07-16 (18:51) — VM gather rhythm hiccup fixed — currency now bar-stable

Operator: "rhythm hiccup in bar 18." Diagnosis: currency resolved PER-RUN, so a run drawing the
mined 8th grain became a contiguous 8th-note BLOCK mid-bar (bar 18 beats 2.75-4.25 = three 8ths
between 16th runs), halving the pulse mid-bar -> a lurch. Fix: resolve_currency now uses the
BAR-STABLE ordinal (ctx.bar_ordinal0) like contour/direction, so every run in a bar shares ONE grain
-- no mid-bar switch. Cross-bar currency variety survives (a whole-bar coarse grain reads as a
deliberate breath, not a hiccup). All three gather bars now render uniform 16ths -> continuous
driving arpeggio, the cadence-arch descent (bar 20 final beat) intact. 0 error/0 warn, deterministic,
25 realizer tests + lawcheck clean. FLAC re-delivered as prelude_fortspinnung_C_1001. Awaiting
operator ear + commit approval.
