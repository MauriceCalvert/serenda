## 2026-10-08 (14:56) — Toccata fragments study, companion studies, paired-ideas composer

Toccata study session (branch s/bwv911-fragments). The operator observed that Bach builds the toccatas from small,
often scalar runs, subject-and-countersubject-like, restated with transposition in near-lockstep rhythm. Measured
and confirmed; full record in docs/Tier3_Design/toccata/toccata_fragments.md (index toccata/_readme.md).

- BWV 911 and then 910, 912-916 as repeated fragments of the top and bottom lines: fugues 77-91% of outer-line strikes
  inside a repeated fragment, free sections and Adagios 28-69%.
- 911's fugue read as two ideas (the operator's cuts: subject 1.2.5-2.1.5, countersubject 4.1-5.4.75), with a
  variation by relative pitch at bars 12-13; weave maps per fugue for all nine.
- What varies on restatement: inner note values change 1%, first 7%, last 8%; steps kept 81%, leaps changed 65%.
  Independently the rule of Giraud, Groult & Leve (CMMR 2012).
- Three papers applied: CMMR 2012 subject ends; ISMIR 2012 episodes as harmonic sequences (in the filler study);
  Forth & Wiggins 2009 SIATEC set cover over every voice -- 911 has exactly two primary patterns, the operator's two
  ideas.
- Companion studies: key journeys (toccata_keys.md; 915/2 is in B-flat major, toccata.md S2.2 rule 5 corrected),
  struck chords (toccata_chords.md), filler (toccata_filler.md).
- Built: src/paired_ideas (subject + countersubject composer for 911's case, and the rhythm-keeping variation
  operator), rules data/mined/toccata/fugue_ideas.yaml mined by tools/mine_toccata_ideas.py, 25 tests
  (tests/paired_ideas_test.py), demos to d:\downloads\serenda\paired_ideas\ (not yet heard).
- The operator's earlier Barok fragments code reviewed (pitch-string repeats on one line, Sequitur, a fragment
  scheduler).

Next: tools/../_prompts/toccata_implement.md -- analyse how to implement the findings in the toccata build.
