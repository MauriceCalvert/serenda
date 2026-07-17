## 2026-07-17 (15:51) — 2-voice dances + way_of_working

2-voice dance reversion (operator ruling: everything STRICTLY 2-voice) + way_of_working method.

ROOT CAUSE (corpus read, bach.db English Suites): gavotte/bourree are 2-VOICE counterpoint (tune + independent bass), NOT melody-over-triad. The 4-voice arioso surface imposed on the dances was the root of a 3-session whack-a-mole (4 voices on a 3-note triad structurally force parallels no voicing search can dodge).

CHANGES:
- gavotte/bourree -> 2-voice periodic gait (render_melody_core, like the ear-approved minuet); voice_count 2, idiom chordal, ensemble harpsichord. Sarabande already 2-voice. All 3 compose 0-fault; APPROVED + rendered to d:/downloads.
- arioso/siciliano -> 2-voice surface recipe: new two_voice register + bass_line accompaniment (a harmonic ROOT bass -- the arioso's strong-beat appoggiaturas need a harmonic bass, not derive_bass's consonant one). Arioso composes clean 2-voice at 28 bars; siciliano blocked on an ORTHOGONAL subject-gen 6/8 gap (operator's other thread).
- trace header now stamps the bpm (=== genre / affect / key / N bpm ===).
- workflow/way_of_working.md (operator-approved method: analysis-first, predict-before-run, one confirming compose, stop-on-surprise); CLAUDE.md points at it first.

KNOWN/DEFERRED: dance identity is generic gait rhythm (gait-first, ear-gated); light bass vs corpus's active bass; arioso length-sensitivity (overflow>28, palindrome<28); siciliano subject-gen.
68 targeted tests pass, lawcheck + validate clean.
