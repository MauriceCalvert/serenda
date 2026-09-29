## 2026-09-29 (22:28) — Publish audit: every bundle recomposed on master; 003's republish projection fixed, its engine refusal recorded for item 33

Every published bundle recomposed from its own .brief on master 1f2bd51e9 (the publish_folder projection, humanisation 0.4, publish's E010 and device attestation read as reports), into serenda-wt/publish-audit/output, never publish/.

- 005, 006, 008, 009 Dm, 009 Fm, 010: compose, 0 errors, .note byte-identical.
- 004 (duetto A/12241): composes, 0 errors, attestation holds; ONE note moved of ~800 (bar 2 beat 1.5, upper voice, B4 -> C#5; harmony at bar 2+1/4 E I -> E IV). Mover proven by composing 7a374ab19^ (identical) and 7a374ab19 (moved): "the countersubject leaves the fourth where the answer does", the approved duetto D/37 rule. Republish candidate.
- 007 (sinfonia G/2004): refuses at resolve -- consort `sinfonia_trio` renamed `wind_trio` (937cd3646, 2026-09-28). Through wind_trio it composes, 0 errors, but is a different piece: its subject row `subject_C_1486_136` left the library in the W7 re-sweep (7a048d98f, 2026-09-23), so the seed draws prize_C_1210_193 (539 -> 450 note lines). The operator's and the N-voice lane's; nothing changed.
- 003 (scarborough_fair, imported 4-bar subject in 3/4): refused first because publish_folder._brief_dict dropped the brief's subject_length_bars (the invention seed re-drew 1 bar; no library for frame 3-4_1bar). Fixed: the key is passed back like the metre, with must-accept/must-reject tests; screen moved no note. It then refuses by construction at the development draw (areas [7,6,6,6], minimum 6, one affordable device, the exchange@8 owed since 2194e89a7 needs a second and 12 bars in one key). Recorded for item 33 in algorithmic_fingerprints.md.

Republish candidates: 004 (moved), 007 (operator's call). 003 cannot recompose until item 33 lands.
