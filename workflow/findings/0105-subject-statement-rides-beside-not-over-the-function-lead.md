---
id: 105
slug: subject-statement-rides-beside-not-over-the-function-lead
severity: low
scope: src/mix/resolve (_voice_lead_spans / role assignment), docs/Tier4_Specs/render_mix.md (section 4.2)
rules: [A003]
blocked_by: []
disposition: open
---

# A subject statement rides BESIDE the function-lead, not OVER it: the duck does not let a non-lead subject voice win the foreground outright

## Repro / evidence

Render-mix M3 audition, sinfonia C seed 42 (and seed 7), via Bob's score
audition of `scratchpad/audition/.../sinfonia_C_42.note` against the lead
timeline.

The exposition states the subject S-A-B in voices 0@bars1-3, 1@4-6, 2@7-9.
The lead timeline (`function_schedule x phrase_grid`) makes the function-lead
**voice 0** over bars 7-9, while the bass (voice 2) STATES the subject there.
The stretto subject-statement exemption (render_mix spec section 4.2) holds
voice 2 un-ducked — but it does NOT duck the competing function-lead. So at
7-9 voices 0 AND 2 are both at lead level while voices 0/1 chatter sixteenths
high above the bass subject:

```
role(voice, t) = LEAD  if voice == function-lead OR exempt(voice, t)
               = DUCK  otherwise
```

Both the exempt subject voice (2) and the function-lead (0) resolve to LEAD,
so the bass subject shares the foreground with a busy, higher, non-thematic
line. Bob: "the bass entry at 7-9 is the worst-served of the three subject
statements ... the bass's stretto exemption is weaker than the inner voice's
natural treatment" — at bars 4-6 the inner-voice subject IS the function-lead,
so voice 0 ducks out of its way; at 7-9 the bass gets no such clearance.

The asymmetry: a subject statement that coincides with the function-lead wins
the foreground; a subject statement that does NOT coincide with it merely
joins the foreground. The model is otherwise sound and Bob endorsed it ("ship
the model") — this is the one structural flaw.

## Proposed resolution (not yet implemented)

A subject statement should win the foreground OUTRIGHT: when an exempt
(subject-stating) voice is NOT the function-lead, AND the function-lead is NOT
itself stating the subject, duck the function-lead so the subject speaks
alone(ish). Preserve the operator's stretto ruling: when TWO voices state the
subject simultaneously (a real stretto), BOTH stay up (the stretto is the
point) — only suppress a function-lead that carries no subject. This is a
refinement to `_voice_lead_spans` / the role resolution in `src/mix/resolve.py`
and a clarification to render_mix spec section 4.2; it is ear-gated like the
M3 magnitudes (the perceptual win depends on the duck depth doing the work).

Severity low: the duck MODEL is sound and shipped; this sharpens one subject
entry per piece. Filed from Bob's audition so the model can merge while the
refinement is queued.
