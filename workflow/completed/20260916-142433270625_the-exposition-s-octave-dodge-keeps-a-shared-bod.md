## 2026-09-16 (14:24) — The exposition's octave dodge keeps a shared-body pair's register order (#0408)

#0408, branch s/f0408-exordium-crossing (ear-gated; the coordinator decides the merge).

Corpus first (canonical.db, the countersubject mine's own exposition window, plus BWV 802-805 and 961;
worktree output\f0408\measure_exposition_register.py/.out): Bach's counter-subject is on its own side of the
answer at the answer's entry in 54 of 54 expositions, and in the four bars from the second voice's entry of
all 21 two-voice movements (1,035 verticals) there is no crossing and no unison. There is no target gap (3 to 31
semitones at the entry), so the ORDER is the invariant, not a distance.

Design: the dodge prices only SEATS -- a line inside MIDI and its instrument's compass (Scoring.voice_compass,
L003) that keeps its register order strictly against every voice sharing its body (Scoring.voice_bodies and
voice_layout.from_scoring, L004). No seat refuses by name. dodge_octave takes the Scoring; _find_safe_octave
requires compass/events_above/events_below (L031 -- the defect was a defaulted-off relation). The dead
voice_below, _CROSSING_PENALTY and _count_crossings are removed. A price was rejected: at the old 500 the crossed
seat of G/1005 (50 + 500) would still beat the uncrossed one (1075).

Predicted on paper by replaying every seed's exposition from its drawn row (output\f0408\predict_exordium_seats.py),
then ONE confirming batch (duetto G 1000-1009, invention C and Am 1000-1004). All held: 48/48 score files
byte-identical over 16 pieces; G/1005 changes only bar 2's upper voice (E3 D4 A4 D5 -> E4 D5 A5 D6), 0 errors;
G/1004 now refuses in the exordium, named (its answer climbs to A5); G/1009 and Am/1004 refuse with identical
traces. Tests: 47 targeted pass (new tests/exordium_register_order_test.py, 5 fixtures).

Bob (blind, G/1005 after): still NOT FIT, but bar 2 is no longer the worst fault; the counter-subject now lands a
sixth above the entry. What still widens bar 2 is the answer's octave drop -- filed #0436 (answer_pitch_levels wraps
a tonal +4 step to -3; all 322 tonal rows of the committed frame are octave-displaced). Bob's plunges at bars 6-42
are the entry planner's counter-subject seat, not the dodge -- filed #0435 (12 of 105 lower-voice-led entries in
the batch fall an octave or more; G/1005's inversions open under the lead).
