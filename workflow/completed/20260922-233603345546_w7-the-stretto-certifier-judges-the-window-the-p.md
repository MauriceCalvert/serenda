## 2026-09-22 (23:36) — W7: the stretto certifier judges the window the piece sounds -- the companion tail, the join and the mirror's overhang

**The stretto certifier now judges the window the piece SOUNDS** (operator ruling 2026-09-22, algorithmic_fingerprints.md 5.1 item 5: fix before the W7 re-sweep).

Repro: duetto G/1007 bar 23, mirror_stretto@3/8 of prize_C_74_04 -- B3/B3 then D4/D4 at the leader's join into cs1's tail (blind Bob named it; carried in todo.md).

Root (not what the todo guessed): the certifier judged only the overlap of the two STATEMENTS. Over the follower's overhang the leader plays cs1's tail (#0500), and nothing judged it: (1) under a MIRROR stretto cs1 was never certified against the inversion the follower sounds; (2) under every delayed entry the tail's verticals sound `delay` later in the bar than where the pair certified them, so a weak-beat 5th lands on a downbeat; (3) the JOIN from the subject's last note into the tail is a motion no certification saw. And a fourth, renderer-side: cs1's pitch levels count from cs1's OWN head, so appending them to the subject's put the tail in the wrong octaves (G/1007 rendered D4 B2 C4 D4 where the line is D4 B3 C4 D4).

Fix: `counterpoint.stretto_tail.lead_line` builds the leader's whole line ONCE -- the tail moved into the subject's contour frame, joined by the diatonic step in -3..+3 (a contour decision fixed by the two degrees, not a pitch-proximity octave, L025). The entry planner seats it, the renderer emits it, and the self + mirror passes of the certifier judge it (alignment stays on the statements). The ANSWER pass keeps the bare statements: no treatment renders an answer follower at a delay, and its companion would be the transported cs1. The subject demo now reads the pair's certified mirror delays instead of recomputing them (W7 spec section 7's fidelity bug). tools/probe_stretto_gate.py judges the same window: 0 disagreements over 28,768 offsets.

Measured, every committed row re-certified: live offsets 1,756 -> 641; prizes 23 / 13 / 17 / 0 / 0 / 0 against 33 / 13 / 26 recorded (1-bar 2v / 1-bar line / 1-bar 3v / the 2-bar frames). A first cut that also hung the tail on the answer pass gave 476 and 5 / 5 / 5 -- refuted as judging a line no piece plays.

Confirming compose, G/1007 on the UNSWEPT library: the tail now D4 B3 C4 D4 (1 note moved); the bar-24 unison stays, as predicted, until the re-sweep drops 3/8 from that row's manifest. Tests: 188 + 114 targeted green; new tests/stretto_rendered_window_test.py rejects the G/1007 case and pins the frame fix. lawcheck clean; M008 measured (subject_dcp_stretto.py at 80, the cap).

Next: the six-frame re-sweep on this certifier (ruled NOW), then blind Bob ranks the demos.
