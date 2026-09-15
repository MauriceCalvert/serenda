## 2026-09-15 (21:37) — #378 artefact detector reads each voice as its line; double-stop overlap fixed

VERDICT: #378 fixed at the producer, labels only; the notes do not change. Commit pending operator approval.

ROOT. theory.artefact_detect.detect read a voice as a plain onset-sorted list of notes. The one same-voice
simultaneity the engine admits is an equal-duration co-onset double-stop (duetto pseudo-third, Device D);
its lowest member is the line, as the checker (_split_by_voice) and engraver (output.chord_group) read it.
Read as successive notes, each member had its PARTNER as neighbour, so the geometry fell silent and a
member foreign across a slot change fell through to `pedal`; and every member got its own label, giving
two labels at one instant on one strand. That is exactly the reported "'pedal' starts at 159/16, inside
the previous label which runs to 163/16" (a 1/4 double-stop at 159/16).

REPRO. The original C/1001 command no longer fails on 5bf772b7 (the subject changed); duetto C and G at
seeds 1000-1006 show no abort (11 pieces, 14 double-stops, none labelled). The unit repro
(tests/artefact_detect_test.py) produced two `pedal` labels at 3/8 on the unfixed detector, and the writer
aborted with the finding's message.

FIX. The line reading moved into src/theory/voice_line.py (voice_lines). The checker's _split_by_voice
delegates to it (same verdicts), and detect reads it (L017; theory may not import checker, A009). A
double-stop now carries at most one label, its head's. A partial overlap or an unequal co-onset pair is
refused at the detector (D008).

VERIFIED. 4 new checks, all failing on the unfixed code (repro, end-to-end engrave, two must-rejects).
Targeted gate: 79 passed. Lawcheck clean; M008 counted (voice_line 21 SLOC, artefact_detect 57).
Confirming compose, duetto C/1001, prediction written first:
.note/.mid/.human.mid byte-identical; 0 errors, 1 warning; engraving completes; .artefacts gained exactly
FREE 38->39, one new label at bar 49 beat 2.50 voice 1 (the head E2 of the {E2,G3} double-stop).

OPEN (operator, additive). An upper double-stop member is never labelled, by the checker's own convention.
Naming a dissonant upper member would need a policy for two kinds at one instant.

SEPARATE, NOT FIXED. Duetto C/1002 and G/1002 raise "no rhythm transform yields a clean two-voice texture"
at episode bar 7. G/1005 raises "MIDI out of range: line at opening=(6, oct 7)". The
annotation_build._artefact_labels docstring still points at analysis.artefact. annotation.md has no S5b
artefact section, though model.py and annotation_ly cite one.
