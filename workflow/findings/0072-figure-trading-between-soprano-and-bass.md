---
id: 72
slug: figure-trading-between-soprano-and-bass
severity: low
scope: figuration/figuration_renderer
rules: [D005, D011]
blocked_by: []
disposition: open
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
