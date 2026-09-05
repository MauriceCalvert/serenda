## 2026-09-05 (22:03) — #0344: the closing ritard and the solo stacked two density collapses

Operator: 0344 next. Root-caused three layers from where the finding looked, fixed, ear gate PASSED.

## The finding's "PINNED" root was wrong (recorded first, at 42cfced1)

It blamed harmonic-slot granularity -- body half-bar slots, solo full-bar. The piece is
`harmonic_rhythm: bar`, so `slots_per_bar` returns 1 for EVERY bar; the section even said "one
root/bar for every device" and concluded the opposite. And no "pre-cadence broadening" exists in the
figuration path at all (grep `broaden` -> cadence-side only).

## The real root: two density collapses on the same two bars

`climax_placement.liquidation_block` returns the LAST walked block and
`device_schedule_climax.transform_block_cell` AUGMENTS its cell -- the slice's universal contract,
"CLOSE with a written-out ritard: density collapses 2-5x" (15/15). Mined and correct. The walk placed
`D.solo` last, so the liquidation panel IS the solo panel: the augment halves the notes, seam 3b
drops the bass, and a moto-perpetuo prelude plays three bare crotchets with nothing under them.
Neither mechanism is wrong; their conjunction is.

**The fix had its own precedent in the same function**: the DIMINUTION is already declined where the
peer carries the lift ("the corpus states the far-point break devices as ALTERNATIVES, not a stack").
`transform_block_cell` now applies that to the other end of the arch -- a solo block states the
ritard by its own tacet and keeps the running figure.

MEASURED, prelude Bb/22, predicted then composed once: solo bars 23-24 upper voice 3@1/4 -> **6@1/8**
(the body's rate), lower still tacet, body and close unchanged, 26 bars 0 errors 0 warnings. Seeds
23/24/25/26 recompose BYTE-IDENTICAL. Direction (A) of the fix sketch, by the correct mechanism, with
no change to the figure trajectory -- the S13.7 proof is untouched.

## Two wrong turns, discarded rather than shipped

- **Relief blamed first, cleared by measurement.** My instrument reproduced S10.2 exactly (78
  movements, 4245 bars, 5.14%), and Bach's relief runs are 80.9% isolated but runs of 2-3 are
  ordinary (7.6%, 3.8%) -- a 2-bar run is not anomalous. Built a guard excluding solo bars from
  relief, composed, it changed NOTHING (this piece's relief set is empty), reverted it.
- Worth keeping from that detour: **94.5% of Bach's relief bars keep the movement's usual stream
  count** (206/218) -- he does not augment and drop a voice at once, which independently corroborates
  that stacking two thinnings is the defect.
- A regression of my own blocked the repro first: the #0347 re-mine put prelude Bb/22 at 1 range
  error because the retrieved-final seat had floors but no ceiling. Fixed at `ef1a05f5`.

## #0359 filed, not fixed

Operator's ear on the A/B: *"in both, bars 23-24 are solo soprano, why?"* Because seam 3b drops the
bass with a hardcoded `voice == 0` -- no draw, no data. Measured the preludes slice: of 149
single-line bars in 26 two-voice movements, the upper survives 121 (81.2%) and the **LOWER 28
(18.8%)**, with one WTC I prelude doing it 9 times. So the literal is right 4 times in 5 and wrong
the fifth. Filed as #0359 (L029) rather than fixed inline: a different axis, and a bass solo leaves
the surviving line in the bass compass where the register frame's gather target and the S13.7 walk
stamp both assume the upper voice carries the figure -- that interaction needs measuring first.

Gates: 35 climax/device tests pass, lawcheck clean, new fixture file with the must-reject (a plain
liquidation must STILL augment -- declining it everywhere would delete the mined feature).
