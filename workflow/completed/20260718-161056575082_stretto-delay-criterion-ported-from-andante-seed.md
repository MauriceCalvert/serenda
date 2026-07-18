## 2026-07-18 (16:10) — Stretto-delay criterion ported from andante; seed-42 subject non-strettoable -> stated plainly

Operator flagged a struck 7th in fughetta_C_42 (bar 26 in the stretto: soprano A over
bass B, coincident attack). Traced to the subject generator's stretto handling.

ROOT: the stretto DELAY was the fixed kopfmotiv length; nothing validated the FULL
subject's stretto for anything but parallel fifths. serenda's stretto checks were
binary + parallels-only + head-scoped, so a struck 7th in the kadenz tail sailed
through. Prior art (operator's andante/motifs) already solved this with a
BEAT-STRENGTH-AWARE, quality-scored criterion.

FIX (shipped, Option A): new src/subject_generator/subject_stretto.py ports andante's
criterion -- strong beats take a hard INVERTIBLE-consonance gate (unison/3rd/6th, no
4th/5th), weak beats tolerate a costed passing dissonance, tritone fatal, quality >=
0.6, follower-onset alignment, parallel-perfect guard, semitone space (mod-7 cannot
tell a struck tritone from a 4th). generate_candidate_assembly now chooses the stretto
delay as the TIGHTEST VIABLE offset (or None -> the entry planner states the subject
plainly). Removed the vacuous dead kopfmotiv stretto gate (_check_stretto_at_offset:
checked the head against its own copy at the head-length offset, where they never
overlap -- always passed).

DECISIVE FINDING: seed-42's subject (km=(1,5,4,3) fort=[6,7,1] kad=[6,5,2]) strettos
viably at NO tight delay, even under the lenient beat-strength criterion -- its tail
collides with itself everywhere. So there was never a clean stretto delay to find; the
bar-26 clash was the stretto forcing an unsupported overlap. Outcome: keep the subject,
state it via inversion/statement. Piece is 0 err / 2 warn (the two accepted Root-3
warnings); bar-26 struck 7th gone (last vertical now a consonant C5/G3).

ROLLED BACK (whack-a-mole, per way_of_working hard stops): a subject-replacement GATE
(reject non-strettoable subjects) and a kopfmotiv-viewpoint rewrite both changed WHICH
subject is chosen and, for seed 42, forced WORSE subjects (parallel 5ths/8ves, 27-st
physical leaps) because generate() only gates on the subject STATEMENT, not the whole
piece. The criterion is now used only to pick the delay, not to replace subjects.

DEFERRED to a finding: retire the SubjectPair hand-authored-library tooling; remove the
vacuous score_stretto_viability + weight; full DRY of the remaining stretto checkers.
These touch subject SELECTION / weights / the library subsystem + tests and are a
separate, focused change.

Andante study dossier saved to docs/Tier4_Specs/andante_motifs_study.md.
Audition (harpsichord, Werckmeister III / A415) rendered to D:\Downloads\fughetta_C_42_fixed\.
