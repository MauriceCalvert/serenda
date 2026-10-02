## 2026-10-02 (15:00) — Duetto seat gate + Device D needs a two-note part (range errors cured)

Lane A (/goal, his veto stands): the duetto range-error class, cured at source; plus a playability defect it exposed.

1. The seat gate (src/subject_source_exposition_seats.py, read in subject_source_dcp_select's seed walk).
   - Problem: consort_admits gates a subject on span only, which is octave-invariant, but a line's SEAT on a compass
     depends on its key. recorder_duo G/1000 carried 2 `range` errors on master (the bass recorder's answer in D
     seats nowhere in F3-E5), and oboe_violone 3.
   - Rule: on an imitative two-line frame with two single-line players, every line (subject, the pair's own answer,
     CS) must seat at some octave on both players in the home key and its dominant. A row that does not is
     SUBSTITUTED in the seed walk (as a non-answer-clean row is), never filtered, so every draw whose row seats
     keeps its subject.
   - Measured and refused:
     - a pool FILTER: it re-indexed florence and recorder_alto_bassoon, though their subject seats; Bob then refused
       alto_bassoon, which was FIT;
     - every frame: it hung the 3-line recorder_trio weave;
     - the exact exposition only: it missed later entries.
2. Device D gate (src/episode/episode_pseudo_third.py): the pseudo-third-voice doubling is a chord member in its own
   part, so it needs both exchanging parts able to sound two notes. On single-line players it wrote unplayable
   tenths (oboe_violone b28-29, recorder_duo b20; Bob). The checker does not catch this.

Q1 (D:\q1\a3b3c_after vs seat_final): exactly 2 pieces move (recorder_duo, oboe_violone G/1000, both now on
prize_C_40_1826), 2085 files identical, refusals unchanged, E010 0 on every duetto.

Bob: oboe_violone FIT (narrowly, playable). recorder_duo NOT FIT, but playable: the A-minor middle repeats (every G
duetto's structure, the key plan's) and there are unison touches at b35-43 (the S5.3 collision definition passes
isolated touches). On master it was unplayable.
