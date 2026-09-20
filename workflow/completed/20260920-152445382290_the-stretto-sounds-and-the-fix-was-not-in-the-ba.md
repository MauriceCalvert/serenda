## 2026-09-20 (15:24) — The stretto sounds -- and the fix was not in the bar arithmetic

Step 2 of the #0500 plan, after the operator refused my first framing: *"the number of bars
before/after is irrelevant. the solution must be canonical for N-bar episodes."* He was right, and
the bar arithmetic never had to change. Uncommitted in `s/f0497-prizes` (HEAD `2456b2fa`).

## What I proposed first, and why it was wrong

Widening a delayed entry's footprint left the dominant preparation one bar, the episode solver
refused it, and I read that as "the RESERVATION is a bar short" -- proposing to reserve `+1`
always, or place twice, or make the treatment bar-independent. All three count bars, all three fix
one call site, and all three leave the same hole open at every other window size. The operator
refused the framing outright.

## The actual defect

`render_grids_tile._tiled_tail_grid` tiles the transform's duration pattern across the tail's
window and SHORTENS the last tile to land on the end. When the window is shorter than one tile that
yields exactly ONE position -- and a directed tail is a PATH, departing an opening and arriving at
a target, so one position is not a tail at all. `solver_path.solve_episode_voice` asserts
`len(rhythm_grid) >= 2` and refuses, correctly. The seed is LOST, not rendered shorter.

**The canonical rule:** tile the pattern; if it yields fewer than two positions, DIMINISH it --
halve it, keeping its proportions and so its rhythmic identity -- and tile again, until it does.
Diminution is the musical operation for the same figure in less time, so the tail keeps its
identity instead of flattening to two equal notes. Terminates in `ceil(log2(pattern/window))`
halvings; the cap is a runaway guard, not a knob. The episode's LENGTH stops being the tiler's
business, which is the whole point.

## With that, step 2's own change lands

`entry_planner_build._occupied_bars` stamps an entry's true footprint where the delay is first
known -- `ceil((subject span + delay) / bar_length)`, which is `entry_bars` or `entry_bars + 1` and
never more. Every per-entry consumer then reads one honest footprint with NO change to any of them:
the renderer's write window, the gap finder, the R016 spans, the harmonic windows, the dedup. It
also closes #0466's second half: the seat grid ranks candidates that are now rendered WHOLE, so a
longer delay can no longer hide its own notes from `check_piece`.

## Measured, by step 1's own gate

- invention C/1000 `prize_C_24_1000`: follower **2 of 7 -> 7 of 7**, 0 breaches, 0 errors. Bar 33
  sounds `C4 D4 | E4 C4 G4 G4 G4` against the leader's whole subject. **The first completed stretto
  this engine has produced**, in either genre.
- duetto C/1000, 1001, 1003: 6 of 6 strettos breached -> **0 breaches**. 1000's warnings 2 -> 1.
- invention blind x3 (no delayed entry): **byte-identical** -- same bars, same note counts, same
  faults. Sinfonia C/1000 unchanged (0 errors, 0 warnings).
- duetto C/1001 moved the wrong way: 0 errors -> 2, both `range -- soprano F#6 outside F1-F6` at
  bar 49. #0481's open class, reached because the stretto at 47 now runs into 48. No new fault
  class.

209 targeted tests green; 7 new tiler fixtures incl. the control that a long window is untouched;
lawcheck clean. #0500 and #0502 both `implemented`.

**Not committed -- awaiting approval.** Bob has not heard any of it: what changed is that the
devices now SOUND, which is exactly the thing only his ear can judge.
