## 2026-09-05 (21:14) — #0358: the entry grid may drop the lead an octave, and a DEVICE unpriced it

Operator's ear: *"all the invention_C bar 33 soprano drops very low, normal?"* No.

## Not where the finding guessed

Not the episode layer and not the register plan. Both crossing bars are **stretto ENTRIES in voice
0**, and `_registers_for_entry` is innocent -- at bar 33 it gives v0 `(64,73)` against v1 `(41,50)`,
cleanly separated with 14 semitones to spare.

The defect is the entry SELECTION grid: it searches `lead_drop in (0, 12, 5, 17)`, so it may seat
the lead a whole OCTAVE down, and for a device every term that could price that is switched off --
`voice_crossing` is stripped from the entry tally (development entries are crossing-exempt at the
final gate, #0318), `crossing`/`muddy` are zeroed for GRAIL_DEVICE_TREATMENTS so as not to
second-guess the certified offset, and `voice_compass()` returns the two hands' UNION (S001), so an
octave-dropped soprano is not out of range either. **The device exemption is right about the OFFSET
and wrong about the OCTAVE**: `lead_drop` is a free register choice, not the device. With everything
zeroed, a `lead_drop=12` candidate wins whenever it shaves one warning.

Correlation across seeds is exact and exclusive: every entry whose two voices get the SAME octave
produces exactly 4 crossed attacks, every crossing in the piece is at such an entry, and all are
strettos. Seeds 1002/1003 have neither.

## The corpus set the threshold, not taste

Bach's fifteen two-part inventions (5795 shared attacks, canonical.db): parts cross at **6 attacks,
0.1%**, nine of fifteen NEVER, and the deepest crossing anywhere is **4 semitones** (median 3). The
generated piece crossed at 4.3%, up to **15**. So a crossing past 4 semitones is not a device or an
idiom -- it is the parts swapping roles.

## Fix

`entry_planner_crossing.deep_inversion_count` + `DEEP_INVERSION_SEMITONES = 4`, joining the entry key
as `(errors, inverted, warning_count, crossing, muddy)`. NOT exempt for a device (a canon may cross,
it may not turn upside down) and ranked ABOVE warnings, because the warnings it trades against are
calibrated Bach-LEGAL while Bach's own inventions score 0 on this term by construction.

MEASURED, invention C/1000, predicted then composed once: entry octaves at bars 27/33 go
`{0:5,1:5}`/`{0:4,1:4}` -> `{0:5,1:4}`/`{0:5,1:4}`; crossed attacks 8/188 -> 4/190; **deeper than 4
st: 6 -> 0**; max depth **15 -> 3 st**; soprano floor 48 -> 60; bar 33 soprano 48-65 -> 60-77. 0
errors both times, warnings 2 -> 4 (the designed trade). NO COLLATERAL: duetto G/1000 and sinfonia
Am/1000 recompose BYTE-IDENTICAL -- the guard moves a selection only where a candidate was inverted.

## Residual, recorded not chased

duetto G/1000 keeps 3 inversions of 6-7 st, all at a **mirror_stretto**; since the file is
byte-identical the guard already picked the minimum -- every candidate there is inverted, which is
what a mirror stretto does by construction. And at 2.1% the invention still crosses ~20x more often
than Bach's 0.1%, though now only shallowly: a frequency question, not this finding's role swap.

Gates: 25 entry/crossing tests pass, lawcheck clean, new fixture file with the must-reject pair (a
4-semitone crossing -- Bach's own maximum -- must NOT count, while the older width-blind term does).
A/B at `d:\downloads\serenda\bar33_ab`. NOT COMMITTED: ear gate outstanding.
