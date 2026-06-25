---
id: 72
slug: figure-trading-between-soprano-and-bass
severity: low
scope: figuration/figuration_renderer
rules: [D005, D011]
blocked_by: []
disposition: implemented
---

# The prelude figure should TRADE between soprano and bass (the BWV 856 model)

## Origin (operator audition + Bach corpus study, 2026-06-22)

While building the prelude bass (prelude_full.md S1-S3), the operator's ear
kept asking for a bass with genuine rhythmic variety — "fast vs slow… figure
trading absolutely. the crux is variety". A study of real 2-voice Bach
preludes pins down the device:

- **BWV 856** (corpus piece 541, F major): the running 16th figure passes
  between the hands — bar 1 the soprano runs while the bass walks eighths
  beneath; bar 7 the **bass takes the running figure** while the soprano goes
  sparse. Each voice thus alternates *leading* (fast figure) and
  *accompanying* (slower melodic line), and that is where the rhythmic variety
  and the dialogue come from.
- **BWV 866 / 858** corroborate: the non-leading voice is always a moving
  MELODIC line (never held, never repeated, never a blocky accelerando).

## The idea

The lead voice runs the fast figure; the other voice plays a slower melodic
walking line; the roles **trade between sections**. So the bass is fast when
it leads and slow (but melodic) when it accompanies — rhythmic variety by
construction, plus a genuine two-voice conversation. This is the prelude
moving from "one fixed figure over an accompaniment" toward the BWV 856
co-equal-voices texture, while staying a prelude (figure-driven, not a subject
fugato).

## Why this is deferred (and what ships without it)

Figure-trading is a genuine TEXTURE redesign, not a knob:

- **Register coordination.** When the bass takes the figure it must stay in
  the low register (a narrower upward span) while the soprano's melodic line
  sits clear above it — otherwise the figure's top crosses the accompaniment
  (L004). The figure span and register target must follow the *voice*, not the
  role.
- **Voice-leading rework.** Every parallel-cleanliness guarantee in
  `figuration_renderer` assumes "figure on top, bass below" (the
  imperfect-endpoint invariant; the walking-bass parallel guard). All of it
  must be generalised to hold whichever voice currently leads.

The rest of prelude_full.md ships first **without** trading: a melodic bass
whose rhythm varies fast/slow under the soprano, the climax (dominant pedal +
closing cadenza), and the colour pass (applied dominants, ornaments). Trading
is the variety lift to add once that baseline is auditioned.

## Direction

- Assign a lead voice per section (alternate across spans, D011 voice-agnostic).
- Per-voice register targets; the figure spans within the lead voice's
  register (narrower/lower span when the bass leads) to keep voice 0 above
  voice 1 (no crossing).
- Generalise the imperfect-endpoint invariant and the walking-bass guard so
  the bar-line seam and beat verticals stay parallel-clean regardless of which
  voice holds the figure.
- Size the trade rhythm/placement from the section budget and arc (D005), not
  a fixed schedule.

Wire-but-zeroed + lab-audition discipline; closes on an operator ear verdict.
Related: docs/Tier3_Design/prelude_full.md, #0071 (cadence variety).

## Resolution

Implemented as a **register-role** generalisation of the arpeggio figuration
renderer, defaulting OFF (the composed corpus stays byte-identical), opt-in via
the brief/genre knob `figure_trading: true` and **ear-gated** (this finding
closes on an operator audition, not the green checker).

The crux was that "trading" is NOT swapping which voice INDEX figures — the
renderer already mapped figure→`lead_voice`, and a naive index swap puts the
figure's top above the slow line and crosses (L004). The figure must trade
between REGISTERS while voice 0 stays above voice 1. So a span now carries a
`lead_role ∈ {soprano, bass}` (`FigurationSpec.lead_role`, validated against
`FIGURATION_LEAD_ROLES`):

- **soprano-led** (default): the running figure rides the HIGH register = voice
  0, the slow melodic walking line the LOW register = voice 1. Byte-identical to
  the pre-trade engine (proven by tests/byte_identity_guard_test.py:
  `prelude_C_42` and the broadened inputs re-render unchanged).
- **bass-led**: the figure rides the LOW register = voice 1 (its emergent-melody
  extreme reaching DOWN, `FIGURATION_MELODY_TROUGH_INDICES`), the slow line the
  HIGH register = voice 0. Voice 0 still stays above voice 1.

Every parallel-cleanliness guarantee was generalised from "figure on top, bass
below" to "the upper line over the lower line, whichever holds the figure"
(`figuration_renderer._render_arpeggio_span`, `_span_open_voicing`,
`_bass_line_pos`, `_first_legal_bass`, `_walk_bass_pitches`): the
imperfect-endpoint invariant now closes the figure imperfect against the slow
line on whichever side it sits, and the walk's register window is its side of the
figure's *inner edge* (its lowest tone when it leads from above, its highest when
from below) within the spacing ceiling. The parallel/seam predicates are
interval-class (mod 12), so they already held whichever line is on top — only the
register window flipped. The `#0073` bass-stall guard now watches the SLOW
(non-figure) voice (`figuration_checker`), and the bass-led slow line is kept a
MOVING melodic line by a small deterministic period-3 oscillation of its
complement band + a tie-rotation in the rhythm budget (`rhythm_budget`,
`variety_index`, defaulted None ⇒ byte-identical for the soprano path).

The lead role is sized from the section budget (D005), not a fixed per-index
toggle: the prelude opens soprano-led and the lead flips only at spans long
enough to host a running passage (`_MIN_TRADE_SPAN_BARS`, a one-bar span inherits
the prior role). The chromatic family has a held bass (no walk to trade with), so
a bass-led chromatic request asserts.

Falsifiable fixtures (tests/figuration_trading_test.py): with trading ON the
running figure appears in the BASS voice in ≥1 span and the SOPRANO in another
(the trade happened both directions); no voice-crossing at any shared offset; the
engraved prelude logs zero parallel-perfect faults regardless of which voice
leads; and a unit fixture proves `_first_legal_bass` refuses a lead-SWAPPED
parallel (the walk a fifth ABOVE the figure — the bass-led case the pre-#0072
guard never reasoned about), with a control showing it would accept that parallel
if the guard were neutered.

Gate render (seed 3331, 34 bars, baseline + trading):
`output/gate/0072-figure-trading/` (.note + .trace + .mid each). Bob: the figure
genuinely passes between the hands (bars 1-10 soprano runs / bass walks; bars
13-24 the BASS runs while the soprano sings sparse, thinning to a held note by
bar 24; bars 27-32 the figure climbs back up to close) — a two-voice conversation
with real rhythmic variety, density-check clean (the slow voice never out-attacks
the figure, never chatters, never crosses). Default OFF; awaiting the operator
ear verdict to fully close.
