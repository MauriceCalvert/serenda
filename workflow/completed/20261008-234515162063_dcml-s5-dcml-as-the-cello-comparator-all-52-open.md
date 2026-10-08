## 2026-10-08 (23:45) — DCML S5: DCML as the cello comparator, all 52 open items decided; S8 scarlatti genre study and design

dcml_programme.md S5 built (DCML as the cello's comparator, all 52 open items decided) and S8 studied/designed.

S5. tools/corpus/solo_strings_audit_dcml.py reads a DCML bach_solo movement into the violin reader's own
ComparatorScore; solo_strings_commit_check --dcml audits every cello row against it, TEXT AGAINST TEXT:
the committed cello file is folded (the notated text) and DCML is read in mc order. Expanding DCML by its
`next` was tried and refused on measurement -- its repeat marks are unreliable (1009/5 marks one repeat over
the whole movement, none at the end of A: 1,081 disagreeing bars, every one after the first repeat) -- and
placing measures by the S1 alignment failed where a lone pickup cannot anchor. Text against text: 190 bars
disagree before any decision.

Decisions (R2: DCML a witness; P3: two witnesses repair). DCML + the older independent sequence against
the split, repaired: 1007/1 bar 26 A#3 -> B3; 1007/6 bars 3/11 E2 -> Eb2; 1007/4 A2 under the trilled D#3
(18/26), G2 on beat 3 (24/32); 1007/5 and 1007/7 G2 under the trilled D3+B3; 1007/2 a semiquaver upbeat
(pickup 1/2 -> 1/4, fold starts A 1440 / B 50592 -- B's old start was 96 ticks of silence before its own
upbeat). DCML with the split, closed: 1007/1 12/20/24, 1007/2 36 (a trill on E3, upper note the split's
F#3) and 47, 1007/4 21 and 4, 1007/6 19, 1011/1 43. Played-out trills reduced to DCML's written notes in the
span (the operator's ornament ruling, which had no edition before): 35 reductions, 15 marks (witness DCML,
pass 1), every one accepted by the commit tool's own refusals. Elsewhere DCML alone disagrees and the cello
text stands: 151 bars, now the rows' expected_disagreements (committed bars) -- some are DCML notation, not
readings (1012/1 bars 19-29 an octave up; 1011 scordatura). Check: 73/73 with --dcml. 17 committed cello
files change; ids unchanged (the committed root loads first). The violin comparator edition is not on this
machine (d:\downloads\serenda\sources\comparator\bach-violin\scores missing), so its checks skip; the violin
code path is unchanged but for excluding cello rows. Moves S6: cello_preludes reads 1009/1 and 1010/1, which
feed bowed_prelude/walk_free (ear-gated).

S8. docs/Tier3_Design/scarlatti_genre.md: 68 of 69 two repeated halves, A 40-54%; major A -> V 31/32; minor
A -> v 13, bIII 10, a half close on V of i 9 (the programme's "i (13)" settled), i 3; rhyme (end-aligned, a
lower bound) strong in 9, absent in 19; phrases 4/3/2 bars commonest; HC 250 of 809; RH 1.5x LH notes, hand
crossing over 5% in 13. Stages G1-G4 (binary key plan generalising periodic's medial key; phrase grammar;
keyboard texture on the surface algebra; repeats) wait on R7, the operator's.
