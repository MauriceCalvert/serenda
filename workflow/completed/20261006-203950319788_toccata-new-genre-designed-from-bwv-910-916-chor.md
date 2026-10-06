## 2026-10-06 (20:39) — toccata: new genre designed from BWV 910-916; chords are the engine's gap

New genre opened on the operator's word while the subject resweep blocks the imitative lanes.
Design docs/Tier3_Design/toccata.md, measured from canonical.db over BWV 910-916 (tools/toccata_measure.py:
profile / sections / chords). Chain: opens FREE 5/6, ends on a fugue (+ free CLOSE 3/6), an ADAGIO before a
fugue 6/6, a second fugue in triple time 3/3, all in the tonic. Seams: FREE lands on V 4/5, ADAGIO half-closes
5/7, a fugue before a CLOSE avoids the tonic 2/3. The archived toccata_notes.md grammar is refuted.
Operator noticed the chords: ADAGIO/CONCERTO/closes strike 3-6 notes (<=3 per hand); the engine has never
struck a chord (VoiceCapability.max_simultaneous is carried and unread). Staged: T1 opening (keyboard passaggio
+ the chord technique) -> T2 Adagio -> T3 first toccata on fugue4/sinfonia after the resweep -> T4.
Corpus defects carried: 915/2 duplicates 915/1 from bar 22; 912 stored incomplete.
