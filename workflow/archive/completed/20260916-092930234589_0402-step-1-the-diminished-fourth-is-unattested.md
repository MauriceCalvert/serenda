## 2026-09-16 (09:29) — #0402 step 1: the diminished fourth is unattested, and the third-topped close is itself rare

Two measurement runs on the canonical corpus, both predicted first.

Run 1 hit a hard stop: P0 predicted 35-70 of the 89 two-actuator IAC finals would land
the top voice on a third; 4 did. I had applied the textbook meaning of "imperfect
authentic cadence" on top of a classifier I had already read and paraphrased in the
finding -- interpret_cadence calls IAC any arrival on bass degree 1 that is not PAC or
plagal, and final_arrival reads the approach as the literal previous bass NOTE, which in
a running texture is a passing tone. The P3 set-size guard fired exactly as designed
(set size 1), which is the one thing that went right about run 1.

Run 2 re-cut the population by arrival PITCH instead of by label, and added the 714
interior IAC/PAC cadences:

  * a two-voice final lands its top voice on a third 8.1% of the time; an interior
    cadence 9.0%. The engine draws this close for EVERY imperfect final. That is an
    operator ruling, recorded in the finding, not taken here.
  * 75% of interior third-arrivals reach the third BY STEP (78% with written-out
    ornaments removed), split 25 ascending / 23 descending -- a tie that refutes my own
    W2-P2 reasoning that the dominant's seventh pulls down into the third.
  * of 85 third-arrivals, three leap a 7 up into the third; one is an ornament and the
    other two are MAJOR-key perfect fourths. The DIMINISHED fourth #0402 names does not
    occur at all.
  * where a leading tone is sounded, it resolves to 1 first -- both instances.

Design recorded, nothing implemented: a new additive template final_tenth, soprano
1-7-1-3 over the unchanged 4-5-1 bass, which is the tail BWV 988 writes. All verticals
consonant, the 7 -> 1 over the bass 5 -> 1 by step, the third reached obliquely over the
held tonic. Both pre-refutations in final_family.yaml's land_3 comment are respected, and
the third option that comment demanded now exists. final_neighbour is untouched, so
land_1 and the grid's harmonic rhythm do not move, and the IAC substitution becomes a
no-op instead of growing a branch. Nine metres get their rhythm from one rule: the
resolution takes the final bar's first beat, the third takes the rest.

Checked and did not bite: the cadential trill's positional anchor (PAC-only, so it never
reaches this template) and the hemiola tell (drawn, never consumed).

Reader trap that cost run 1 its 23 sharp keys: tCadence.key is written by
interpret_keyprofiles.key_name in the internal ASCII spelling; decorate_key.parse_key
reads the catalogue's engraved one. Nothing else parses that column, so no finding.

Landed on master as a3c63223. Disposition stays open -- the implementation is an
ear-gated texture change and two rulings are owed.
