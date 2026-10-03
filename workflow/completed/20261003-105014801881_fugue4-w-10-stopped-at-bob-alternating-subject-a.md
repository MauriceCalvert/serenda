## 2026-10-03 (10:50) — fugue4 W-10 stopped at Bob: alternating subject and answer leaves the stuck middle

Lane D2, for the summary session's task on master 3cc704938: take the most frequent fault class named in fresh blind reads of fugue4 (C 1-3, Dm 3-5), then root-cause it, design a fix and make one attempt.

**Class.** The STUCK MIDDLE, named in 6 of 6 reads (bob9). Examples:
- C 1: "bar 17 three times".
- Dm 3: "the same bar, five times ... alone refuses it".
- Dm 5: "five statements on C in F".

**Root.** The plan parks a station and piles 3-5 entries in its key in consecutive bars (arrival, pile x n, panel_start). Every statement walks its levels from the station's tonic, so the identical block rotates through the parts.

**Attempt: W-10.** A key's run of entries alternates subject and answer, as Bach's counter-expositions do.
- `weave_free.answer_turn`: an entry is an answer turn when an odd number of the entries just before it share its key.
- Its level walk then starts at the dominant (`_ANSWER_LEVEL = -3`).
- Gated on the home-apex parts.

**Screen.**
- All 6 pieces 0 errors, all 6 moved.
- N=3 sinfonia C 1 byte-identical (patch recipe).
- Dm 4 lost its bar-37 peroration stretto: the dwell found no lawful tone after the tenor's new low ending. Its pre-W-10 read had already named that stretto a stalled arrival.

**Bob blind, 3 seeds: all NOT FIT, prediction MISSED.** The stuck middle is still a top-two fault in 2 of 3.
- Dm 3: "a treadmill ... on G, on D, on G, on D ... neither a sequence nor a modulation, so the harmony has nowhere to go".
- C 3: the bar-15/16 strettos both lead from the foundation at the station's level, and the run's subject turns repeat (bar 20 = bar 14).
- Dm 5: lost the stuck middle, but heard the C and G entries as shifts up the F-major scale ("its opening semitone becomes a whole tone").
  - The weave's levels are diatonic shifts in the home collection with at most one ficta note, so an "answer" by level is a modal distortion, not a dominant-key answer.

**STOPPED, not landed.**
- The patch is at `serenda-wt\organ-trio\output\n4\w10\w10.patch`; the worktree is back on master's code.
- The lesson for the cure's designer: the pile is the root. Alternating levels is heard as a rotation; devices repeat at the station; any level change distorts the subject.
- Bob names the two cures: a sequence or a modulation. That means entries that move, at the planner's entry/key layer, and is a new design.

**Also frequent across the 9 reads:**
- inner-part collisions or bass mud: 6;
- leaps at task joints, from the subject's octave-dropped tail: 5;
- the Dm row's relative-major close ("ends in the wrong key"): 3 of 5 Dm reads. Library, lane C.

Record: `output\n4\STATUS.md` section W-10.
