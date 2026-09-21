## 2026-09-16 (19:07) — The answer is an exact transposition: contour, accidentals, key windows, second-entry gate (#0436, #0391)

Operator ruling option 1 (fix #0436 and #0391 together, with the answer's key). Measured first: Bach's answers are
exact transpositions (947 matched notes over 52 imitative P1 windows: 92.6% exact fifth/fourth, 6.2% exact tonal swap,
0.5% home-key diatonic; 44/45 major leading tones answered by the dominant's raised tone).

Built: answer_pitch_levels steps upward [0,6]; counterpoint.answer_transposition (exact_alterations,
answer_alterations, second_entry, answer_step_runs); answer_alteration set in pair_export and subject_dcp_render;
exordium answer / counter_subject_with_answer read second_entry; certify.answer_profile judges the countersubject
ABOVE the answer at the octave exchange shift, every answer type; planner keys the exposition answer entry to the
dominant, a tonal answer's fourth-answered runs kept in the home key as EntrySpec.key_windows, one harmony slot per
window (entry_planner_answer, harmonic_planner_answer). A whole-bar dominant key was tried first and failed on the
tonal head (duetto G/1005 pinned: unwarranted C5) -- measured, redesigned to step runs.

Re-swept + promoted 4-4_1bar_bar_2v (3,810 -> 3,911 survivors) and 4-4_1bar_bar_2v_line (4,082 -> 4,095); pairs
unchanged; every listed row clean. invention C/1000 0 errors 0 warnings (was 5 warnings); duetto G/1005 pinned
prize_C_22_55 0 errors; the 3 weaver anchors .note/.mid byte-identical. Blind Bob NOT FIT on both pieces for pre-existing
body faults (#0439/#0368); duetto bar 2 "a correct tonal answer". Unpinned duetto G/1005 refuses in the exordium seat on
prize_C_21_36 identically on master (#0441 evidence). Targeted tests 300+ green, lawcheck clean.
Operator: no more blind exposition A/Bs (memory). Not committed: provenance of the promoted frames must be re-stamped
after the code commit.
