## 2026-09-23 (09:45) — W7 demo fidelity: the stretto leader plays its composed line; committed demos refreshed

W7 section 7, demo fidelity -- built, the committed library refreshed.

- midi/subject_demo.py: in the 2-voice demo's direct AND mirror stretto the LEADER plays
  counterpoint.stretto_tail.lead_line (its statement, then cs1's tail over the follower's
  overhang) -- the line the composer plays and the certifier judges. It used to stop at its
  statement, so a demo could sing a stretto the composed piece fails (prize_Am_71_05, which Bob
  ranked first on the old library and which the rendered-window certifier refuses). The triple
  demo keeps the bare statement: the sinfonia composes through the weave, whose stretto has no
  tail. The joined line is spelled by the melodic rule, which reproduces its certified alteration
  on all 1,467 certified strettos of the 2,044 committed 2-voice rows (measured).
- tools/dcp_render_entry.py: --stem NAME (the flag _readme.md documented and the tool lacked,
  built rather than struck) and --committed, the in-place refresh a renderer change owes the
  committed library: re-render aside, replace a demo only where .mid/.note/.yaml moved (never on
  the PDF, which Ghostscript re-stamps every engraving), never copying the engraver's .ly.
- Refresh, predicted then confirmed exactly: every 2-voice row with a stretto moved and nothing
  else -- 1-bar 382/382, 1-bar line 63/71, 2-bar 20/20, 2-bar line 0/20, 3-voice 0/272 and 0/20.
  The row-files did not move (yaml identical), as predicted.
- Tests: tests/subject_demo_test.py (the leader plays statement + cs1's tail, rhythm cut in
  time, pitches cs1's own by octaves, join <= a fourth; must-reject: the bare-leader demo, which
  fails it -- confirmed against master's renderer), tests/dcp_render_entry_test.py (stem
  selection, unknown stem refused, committed selection, the PDF never a trigger, .ly never copied).
- Docs: _readme.md, fingerprints_w7_subjects.md (item 6, section 7), algorithmic_fingerprints.md
  W7 (and its stale "still owed" item 7, decided NO in 5.1).
- Blind Bob, two refreshed demos: the direct stretto's tail FIT ("no gap and no collision"); the
  refusals are all of the certified MATERIAL the bare-statement demo hid -- the mirror stretto's
  tail (weak-beat ninths/sevenths the certifier costs as passing), prize_C_11_00's held
  strong-beat fourth and the exchanges that invert it. Owed as W7 work (charter section 4 W7).
- master 7cfc7e72c.
