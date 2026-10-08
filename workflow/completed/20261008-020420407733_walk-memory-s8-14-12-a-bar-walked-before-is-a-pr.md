## 2026-10-08 (02:04) — Walk memory (S8.14.12): a bar walked before is a preference breach; repeats 7 -> 2

S8.14.12. Bob's round-2 FLAW: the bassoon plays the same walked bar verbatim in bars 14, 24 and 47 of sinfonia C 2. Measured over the twelve captures: 7 of 308 full walked bars recur, all in sinfonia C 2 and C 4.

Cause: the walk reads no memory across episodes. Cure: one preference unit for a full bar repeating a bar an earlier episode walked (`RunMemory.walked`), charged in both the scalar step and the batch. The fixture plants a memory and checks that the batch order still equals the scalar enumeration.

Dry run, as registered: ten pieces byte-identical; only the episodes that held a repeat moved (C 2: 24, 42, 59; C 4: 22, 38, 66). Recurrences fall from 7 to 2, both inside one long episode, which a memory across episodes cannot see. Costs 74 -> 76. Composes: 0 errors; sinfonia C 2 moved from bar 24 and is re-delivered.

Bob on the moved piece: one borderline BLOCKER at bar 6, which is inherited (the bar is byte-identical to the version he passed). The shape occurs 326 times across the captures and he named it once, so it is left for the operator's ear.
