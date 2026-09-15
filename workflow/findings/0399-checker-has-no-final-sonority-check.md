---
id: 399
slug: checker-has-no-final-sonority-check
severity: medium
disposition: open
scope: checker
rules: [E007, E010]
blocked_by: []
---

## Problem

No piece-checker rule judges the final sonority. #0387's master bug ended sarabande Am/1022 on a bare
fourth (D5 over A2), and the checker reported 0 errors and 0 warnings. E010 therefore let an
unresolved ending through its gate.

#0387 added a render-time postcondition, `cadence_voice_geometry._assert_drawn_third`. It covers only
a close that drew a `third_quality` (a tenth close) on the cadence render path. It does not cover:

- retrieved finals, octave closes and open closes;
- the canon and weave closes;
- any later stage that moves a final note.

Nothing reads the finished surface's last sonority.

## Repro

Verified 2026-09-15 on `33f7155e`:

1. Compose (with the BLAS caps):
   `.venv\Scripts\python.exe tools\compose.py --genre sarabande --home-key Am --seed 1022 --no-pdf --out <dir>`
   Result: 24 bars, 0 errors, 0 warnings, ending C#5 over A2.
2. Copy `sarabande_Am_1022.note`, and in the copy change the last soprano row
   `17.25,73,0.75,0,24,1.00,C#5` to `17.25,74,0.75,0,24,1.00,D5`.
3. Run `.venv\Scripts\python.exe tools\check_piece_cli.py <copy>`.
   Result: `0 hard fault(s)`.

The CLI passes no harmonic grid. The driver path, which does, also reported 0 errors on the original
bug (#0387's repro).

## Fix sketch

A `final_sonority` fault, in its own module (for example `checker/piece_checker_final.py`).

**The sonority.** Take the notes sounding at the piece's last onset, held notes included. Read each
voice as its line (`theory.voice_line`), so a double-stop counts once, by its head. The lowest pitch
is the bass.

**The rule.**
- With a grid, the bass sits on the final slot's root.
- Every upper pitch is a unison/octave, a fifth, or a third (either quality, so a Picardy third
  holds) above the bass, compound intervals included.
- A fourth, sixth, second, seventh or tritone is refused.

**Corpus first.** Run the rule over real Bach through `analysis.proof.corpus_check`, as
`checker_bach_calibration.md` did, and count the movements it would refuse. Internal movements that
end on a half close, or on a bare octave, will show where the rule must bend.

**Tier.** An operator ruling: an error joins the E010 gate.

**Scope.** Piece level only. The two-voice gates (`certify_slice`, `counterpoint.certify`,
`subject_dcp_statement_gate`) call `check_piece` on fragments whose last note is not a close, so the
kind must stay out of them. Put it in the non-error set for those gates, or use a call-site flag;
never infer "is this a fragment" from the notes.

**Must-reject fixtures:**
- a bare fourth over the tonic bass (D5 over A2);
- a sixth above the bass (F5 over A2);
- a seventh (G5 over A2);
- a final bass off the root (C3 under A4).

**Holds:**
- an octave (A4/A2);
- a major tenth (C#5/A2) and a minor tenth (C5/A2);
- a fifth (E5/A2);
- a three-voice root triad;
- a final soprano that re-attacks over a held bass.

## Why its own session

It adds a checker rule and a gate tier. That needs a Bach measurement of real finals, an operator
ruling on the tier, and wiring that stays out of the fragment gates.
