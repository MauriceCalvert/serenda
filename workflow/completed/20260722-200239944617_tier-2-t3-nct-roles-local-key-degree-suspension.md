## 2026-07-22 (20:02) — Tier-2 T3: NCT roles + local-key degree + suspension detector

Built Tier-2 layer 3 (spec bach_clean_decoration_interpretive.md T3): per-note
non-chord-tone role + local-key scale degree, as a dated-snapshot parallel table
`tNoteRole` keyed to `tNote.ID` (never mutates tNote; method/confidence/flagged/run_date).

Modules (analysis/interpret/, pure functional core / imperative shell, M008-clean):
- nct.py            classify(...) -> (role, confidence) decision tree over approach+
                    departure intervals + metric weight + neighbours' chord membership;
                    r015_flagged(...) filter. Roles: chord/passing/neighbour/suspension/
                    appoggiatura/anticipation/pedal/escape.
- nct_context.py    pure input assembly: chord_pcs_at, bass_voice, ordered_voices,
                    pedal_map (bass tone >= 1 full bar = R015 pedal point), local_degree
                    (scale degree in the LOCAL key of the note's bar).
- nct_suspension.py tVertical-based suspension detector: a voice held/re-struck at the
                    SAME pitch into a STRONG-beat DISSONANCE (read from the true sounding
                    interval, not the note-derived tHarmony grid that absorbs it) and
                    resolving DOWN a step. Catches held suspensions the melodic proxy and
                    the harmony grid both hide.
- nct_schema.py     tNoteRole + vNoteRole; idempotent rebuild.
- nct_build.py      driver: suspension set first, else judge each note against the
                    tHarmony span at its onset; approach/departure from tNoteDeco,
                    local key from tKeyArea. --db --run-date.

Falsifiable validators (E007, each with a reject fixture), 15 tests green:
- nct_test.py       passing tone = passing not chord (+reject chord tone stays chord);
                    classify suspension = prepared+strong+down (+3 rejects); R015 flags a
                    leapt-to-and-from dissonance (+reject stepwise/pedal/chord not flagged).
- nct_suspension_test.py  held suspension detected (+4 rejects: resolves up / consonant /
                    weak beat / unprepared attack).
- nct_build_test.py end-to-end: driver reads a passing tone (local degree 2) and R015-
                    flags the leapt dissonance.

Full-corpus run (scratch copy, decorate -> build -> harmony_build -> nct_build):
882 pieces, 1,040,073 notes. Roles: chord 90.6%, appoggiatura 3.0%, passing 3.0%,
neighbour 1.2%, escape 1.2%, suspension 0.85% (8,820), anticipation 0.16%, pedal 0.10%.
Suspension recall 174 -> 8,820 (50x) via the tVertical path; INVARIANT: 0 suspensions
resolve anywhere but down by step. R015-flagged 4.25% (appoggiaturas + escapes + edge
dissonances). Confidence honest: 935,965 chord tones at 0.9, uncertain NCTs at 0.2-0.6
(the spec's verify tail). Local-key degree REINTERPRETS 58.1% of notes vs the Tier-1
home degree; spot-check BWV0781 correctly reads bar 2 as D major (early dominant).

KNOWN LIMITATION (documented, anticipated by the spec): chord 90.6% is inflated by
harmony-grid circularity -- tHarmony is segmented FROM the same sounding notes, so a note
usually sits "in" whatever chord its slice named; genuine NCTs the sparse 2-voice harmony
absorbed read as chord, and the honest ones surface in the low-confidence NCT tail.
Suspensions dodge this because they are found from the true sounding dissonance, not the
grid. A full chord-inflation cure belongs with a harmony-grid refinement, not T3.
