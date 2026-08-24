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

Open — the DETECTION half (gap 1) is landed; the REGISTER half (gap 2) remains, ear-gated.
Surfaced by the 2026-08-24 Device E (implied polyphony) session (`s/duetto-scope`), where Bob
validated the new device but named this pre-existing collapse as a blocker to "signing without
the eyebrow". Coordinate the remaining half with the register/compass work ([[finding 0074]]
compass clamps) and the crossing law (#0318).

## Detection landed (gap 1, checker capability) — `s/findings-323-325`

`check_piece` no longer has the blind spot. A new `voice_unison` fault detects two INDEPENDENT
voices (distinct voice ids, a shared body, not a single voice's double-stop) sounding the exact
same pitch for any duration — the boundary case of `voice_crossing` (`==` where crossing reads
`<`). It is a strict, non-guessed extension of the crossing law: it SHARES the crossing check's
run-fold engine (`_persistent_relation_faults`, one engine, two detectors, L017), its
zero-tolerance threshold (`VOICE_CROSSING_MIN_BAR_FRACTION = 0`, the 2026-08-22 ruling), its
`crossing_exempt` exemption, and its shared-body (#0103) scoping. Device D's double-stop shares
one voice id, so the simultaneous-pair applicator never pairs it against itself — a chord is not
flagged; an octave (12 apart, two distinct pitches) is not flagged.

It gates the PIECE only: `voice_unison` is in `TWO_VOICE_NON_ERROR_KINDS`, exactly like
`voice_crossing`, so the context-free two-voice / DCP / subject / seat gates are byte-identical
(no new pair-gate rejection, no perturbation of subject certification).

**Verified by compose (predict → confirm, no surprise):**
- `duetto --home-key C --seed 1003` → `voice_unison` errors fire on the real collapses (previously
  SILENT). (Bars differ from the finding's 30/38 — this was filed on `s/duetto-scope`; `master`'s
  duetto is a different piece — but the fault class is caught.) The duetto's unisons appear
  WITHOUT crossings, i.e. exactly the blind spot named here.
- `prelude`/`minuet` seed 1000 → **0** unison, 0 crossing (clean pieces stay clean — no flood).
- `invention` seed 1000 → unisons correlate with its (pre-existing) crossings.

**Two decisions left to the operator (E010 tier is his, per constants_piece.py):**
1. **error vs warning.** Shipped as an ERROR by parity with `voice_crossing`. A collapsed piece is
   now unfit for audition (E010) — which is the finding's intent ("a blocker to signing"). Flip is
   one line (move `voice_unison` from `PIECE_ERROR_KINDS` to `PIECE_WARNING_KINDS`) if he wants it
   to inform rather than gate.
2. **gap 2 (the register/compass calibration).** NOT done here — narrowing the lower voice's
   ceiling so it cannot climb into the soprano is a generation KNOB, an ear-gated change (a
   way_of_working hard stop: do not reach for a clamp to make a fault go away). It is the
   generator-prevents half of D010 and belongs with [[finding 0074]] compass work, ear-judged. The
   detector makes the collapse impossible to audition unnoticed in the meantime.
