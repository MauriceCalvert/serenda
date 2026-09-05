## 2026-09-05 (20:39) — #0347: the miner deleted the final chord; re-mined once; #0357 close handover ungated

Operator: do #0347 first, then re-mine once. Done, plus one blocker the re-mine exposed.

## #0347 root, sharper than the finding stated

`vNoteStrict.Duration` is NULL wherever `durationDoubt` is set, and the miner's
`where ... Duration is not null` did not SHORTEN those notes -- it removed them from the query.
**399,068 of 2,007,005 notes (20%)** in Bach's final-cadence movements, touching **987 of 1077**
movements. In BWV 528, BWV 1000 and BWV 543 EVERY voice of the final chord is doubtful, so the
window was built with the final sonority missing and the stored close reported whatever sounded
before it -- the whole explanation for `[7,7,7]`, `[2,4,9]`, `[8,2,2]`. BWV 913 is the second
sub-case: `Duration` for a voice's last note is itself derived from the MIDI gate, so a held final
chord reads as a sixteenth.

## Two wrong turns, both caught by measurement rather than tuning

1. Storing the GATE as the length: gates are not dyadic, `is_dyadic` then rejected whole gestures
   and the library fell to **232**. The gate now answers only "is this voice in the final chord?";
   the stored length is notational and runs to the close.
2. Diagnosing a dropped final found a defect I shipped in `a83f4949`: since #0352 the strata rejoin
   held notes PER LINE, so `hi` and `lo` have different lengths, and the miner's `distinctness`
   zipped them positionally against `len(hi)`. Miner-only (the draw reads the stored value) so no
   composed piece was affected -- but this re-mine would have baked it in. Now measured per attack.

## Result of the single re-mine

Library 537 -> **405**. Minor 4/4 three-voice survivors **1 -> 3** (578, 599, 639) -- the minor
sinfonia's close is no longer seed-invariant, this finding's headline. Major **8 -> 10**. The 210
refused as non-arriving were never usable: `_appropriate` already requires `final_pc_lo ==
tonic_pc`; the N-voice path never checked it, which is how finals whose stored "final" was the wrong
sonority were surviving the walk. D010 -- the miner now prevents, counts and names them.

Addendum shipped as a RANKING, as specified: `draw_voices` walks its survivors twice, preferring one
that sounds the third. Admitted set unchanged, so no pool can empty. Every major 3-voice draw now
sounds the third (BWV 553's bare `[0,0,0]` no longer drawn); minor falls to tier 2 because none of
its three sounds one. Sketch item 3 (the surface-tolerance question) is NOT needed -- the minor pool
tripled without touching it.

## The blocker the re-mine exposed: #0357, filed and fixed

On `invention C/1000` the new draw seated onto the compass floor -- C4/G1, BELOW the body's own
floor of 33, against a frame whose gather targets are 70/47. My first hypothesis was a frame-span
cap; **the corpus refuted it** (Bach's own two-part invention finals span 24-45 semitones; the
offending close spans 29). The real cause: `attach_register_plan` returned early on
`not plan.figurations` and the handover stamp was its LAST statement, so the close handover was
prelude-only and every IMITATIVE genre kept the finding-0316 compass-floor seat. Having figuration
spans has nothing to do with whether a close can be seated. The stamp now runs before the
walk-stamp guard; same seed, same piece, the close moves to **C5/G2**, onto its targets. Filed as
#0357 so it can be ratified or reverted independently of #0347.

## Gates

232 cadence/close/register tests pass; lawcheck clean on all edited modules; new fixture file
`tests/bach_finals_window_test.py` (7, including the two must-rejects: a doubtful note away from the
close stays excluded, and no gate-derived duration is ever stored). Composes, all 0 errors:
invention C/1000 (37 bars), sinfonia Am/1000 (28), duetto G/1000 (48).

Close registers before -> after: invention 48-84 -> 43-74; sinfonia 45-81 unchanged; duetto 43-79 ->
38-69 (the duetto's is the case most worth an ear -- the handover puts the bass ~6 st below home by
design). A/B at `d:\downloads\serenda\remine_ab`. NOT COMMITTED: ear gate outstanding.
