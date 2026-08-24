---
id: 0325
slug: unison-collapse-in-two-voice-texture-undetected
severity: medium
disposition: open
scope: src/checker/piece_checker_crossing.py, src/common/domain_scoring.py
rules: [D012, L004]
blocked_by: []
---

# The lower voice collapses to a unison with the upper, and the checker detects nothing

## Symptom

In a two-voice piece where the lower voice's compass reaches high (e.g. the duetto, whose Device B
tenth-lift seats the CS up an octave-plus), the lower line can climb into the upper voice's register
and land on the **same pitch** as the upper voice, then recover by a leap of a seventh or more. The
texture momentarily folds into a single audible line — the two-voice frame collapses.

Bob (isolated perceptual read, 2026-08-24) names it as a real fault, twice, and had flagged the same
class in a prior session (the #0318 work): *"the lower voice climbs right up into the top's register
and they touch the very same pitch (G, then F) ... it feels stuck together for a beat"*.

## Repro

`compose --genre duetto --home-key C --seed 1003` → **bars 30 and 38**: both voices on G4, then F4
(a bare unison), the lower voice then dropping by a seventh. `check_piece` reports **no fault** —
`_check_voice_crossing` only fires when the lower voice sounds strictly BELOW the upper (a crossing);
an exact unison is neither a crossing nor caught by any other kind.

## Root cause

Two coupled gaps, neither Device-E-related (these bars are exchange episodes / entries, not compound
episodes):

1. **Detection gap.** The crossing check tests `lower < upper`; a unison (`lower == upper`) between
   two independent voices in a texture that is meant to stay two-voiced is undetected. It is the
   crossing check's blind spot, not a new kind — a same-pitch simultaneity between two non-chord
   (non-double-stop) voices is a texture collapse worth an error/warning under L004's spirit.
   (Distinguish from the duetto's DELIBERATE double-stop, Device D, which shares a voice id and is
   read as a chord — that is a single voice's chord, not two voices colliding.)
2. **Register gap.** The lower voice's playing compass runs far too wide (A1–C5, over three octaves),
   so the exchange/entry seating is free to place it in the soprano's register at all. Narrowing the
   lower voice's ceiling so it stays a bass would remove the collapse at its source (the generator
   prevents; the checker detects — D010).

## Disposition

Open, its own thread (a checker capability + a scoring-compass calibration). Surfaced by the
2026-08-24 Device E (implied polyphony) session (`s/duetto-scope`), where Bob validated the new device
but named this pre-existing collapse as a blocker to "signing without the eyebrow". Coordinate with
the register/compass work ([[finding 0074]] compass clamps) and the crossing law (#0318).
