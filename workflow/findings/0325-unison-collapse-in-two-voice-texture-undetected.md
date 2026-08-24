---
id: 0325
slug: unison-collapse-in-two-voice-texture-undetected
severity: medium
disposition: implemented
scope: src/checker/piece_checker_crossing.py, src/common/domain_scoring.py, src/episode/episode_planner_register.py, src/episode/solver_pair.py, src/episode/render_certified_context.py, src/episode/render_certified_exchange.py, src/episode/render_certified_arpeggio.py
rules: [D010, D012, L004]
blocked_by: []
---

# The lower voice collapses to a unison with the upper, and the checker detects nothing

## Resolution (2026-08-24) — gap 2 (generator-prevents) landed; both halves now done

The REGISTER half (gap 2) is fixed at its three real sources -- not by the forbidden
"clamp the compass to hide the fault" knob the finding warned against, but by the same
structural invariant the entry planner and the crossing law (#0318) already carry, extended
to the episode paths that lacked it:

1. **Episode register enforces NON-OVERLAP** (`episode_planner_register._separate_overlapping_
   registers`). The episode register interpolant WIDENS both voices' bands toward the climax
   (unlike the entry planner's `register_target`, which narrows), so at high tension the two
   bands grew into each other and the free figuration collided. A new floor -- the dual of the
   existing proximity coupling -- pushes adjacent voices apart to a `_MIN_VOICE_GAP` whenever
   the bands would overlap, mirroring the entry planner's S10 non-overlap. This is the ROOT:
   it also cleared the two `physical_leap`s that came from the soprano sinking into the bass
   register and then leaping octaves up to the next entry (organ's 24-st ceiling).
2. **Joint-solve DP prunes the unison vertical** (`solver_pair.solve_episode_pair`). The
   crossing veto (`is_crossed`) excludes equality by design, so a bare unison survived it; the
   DP now prunes `l_c == f_c_reg` too, keyboard-scoped (`enforce_no_cross`), selection-not-repair
   exactly like the crossing prune (falls through if genuinely infeasible, L030).
3. **Certified render gates drop unison candidates** (`render_certified_context.clears_unison`,
   wired into the exchange and arpeggio gates beside `clears_crossing`). The sibling of the
   #0318 crossing gate: a seated development/arpeggio that collides to a unison is dropped so
   the ranker keeps a separated seating.

Verified (predict -> confirm): `duetto --consort organ --home-key C --seed 42` (the operator's
piece): voice_unison **32 -> 0**, physical_leap **2 -> 0**, total **40 -> 4** (the 4 residual are
`chord_not_stated`, the separate #0314 fall-through-chord-statement work). Cross-genre sweep, no
regressions and broad improvement: duetto organ 41 5->3, 43 13->9; invention seeds 1000 2->2,
1001 9->7, 1002 10->2. 136 targeted tests pass; lawcheck --new-only clean. The RESULTING texture
is still the operator's to audition (E010) -- the collapse is gone, whether the wider separation
sounds right is his ear.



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

Implemented — the DETECTION half (gap 1) landed on `s/findings-323-325`; the REGISTER /
generator-prevents half (gap 2) landed 2026-08-24 (see ## Resolution above). Surfaced by the
2026-08-24 Device E (implied polyphony) session (`s/duetto-scope`), where Bob validated the new
device but named this pre-existing collapse as a blocker to "signing without the eyebrow". The
resulting wider two-voice separation is ear-gated (E010) — the collapse is eliminated; the
operator judges whether the texture sounds right on audition.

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
