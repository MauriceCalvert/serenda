## 2026-10-05 (20:08) — Paced organ pedal: the inversion entry states the subject as written (is_full_subject read by pace_for, presence, census)

plan_fidelity_spec.md S8 producer cure 1, built after S1a stopped the S8.5 build (design S8.7).

Root cause (Stage F's UNRECORDED E3/E6/E9/E13 at organ_trio C 1 and C 2 bar 8): the inversion device's line is named "S" + "inv" + axis (weave_line.inverted), and WeaveComplex.pace_for exempted only the role "S" from a paced part's grid -- so the planned inversion entry on the organ pedal was paced into a skeleton (2-3 of its 9-12 notes at their onsets), the fault Bob named at O.1b ("the paced subject as a skeleton, never an entry"; E011's 2% bar does not apply). weave_presence.silenced and the role census read the same role == "S".

Cure at source: the one predicate common.domain_realisation.is_full_subject (Stage F's, tightened to refuse a cell of the inversion, "Sinv3[0:4]", as its own docstring says) is now read by pace_for, weave_presence.silenced and the role census; the "inv" tag has one home (INVERSION_TAG) that weave_line.inverted names lines with. Tests: full_subject_role_test (the inversions admitted; cells, countersubjects, malformed names refused), weave_pace_test and weave_presence_test extended.

Screen (7 pieces, one compose, against the S0 screen): fugue4 C 1, trio_sonata C 2, sinfonia C 1, organ_trio C 5 and C 6 .note byte-identical; organ_trio C 1 moves 0.9% (bar 8's pedal only: the inversion in its own 16ths); organ_trio C 2 moves 8% in bars 8-10 only (the bar-8 inversion block takes another candidate once the gate sees the real pedal line; same subject; 9 -> 6 warnings). 0 errors everywhere. The E3/E6/E9/E13 UNRECORDED lines are gone on both.

Bob (four blind reads, the moved piece beside its pre-change piece): organ_trio C 1 bar 8 was 'the pedal wobbles in place (D3-B2 for the whole bar)', now 'the pedal plays the subject in inversion, in semiquavers -- legitimate'; organ_trio C 2 bar 8 lost its manual collision (unison then seconds) and the pedal inversion is one of the three things he calls earned. Every other named fault is in the pre-change read or in unmoved bars: inherited. Released.
