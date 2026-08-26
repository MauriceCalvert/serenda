## 2026-08-24 (16:13) — duetto register-collapse fixed (0325 gap 2); logging flood fixed; fork-1 chord_not_stated operator-gated

Session on the operator's duetto (--consort organ, seed 42, prize_Am_985_00). Three landings on master.

1. LOGGING FLOOD (44d1f2e8). check_piece logged every error to the console on EVERY call, and it is an
internal oracle called dozens of times per compose -- flooding the console with transient faults from
candidate surfaces that never reach the piece (the bar-18 crossing/parallel repeats the operator saw).
Fix: check_piece only RETURNS; a new report_faults() logs ONCE on the final surface, at the two display
sites (driver_pipeline._gate_and_score + check_piece_cli). Each final fault now logs once.

2. UNISON/REGISTER COLLAPSE = finding 0325 gap 2 (036c0a46). The two voices collapsed to unison
(32 errors) and the soprano sank into the bass register then leapt over two octaves to the next entry
(2 physical_leap, exposed by organ's 24-st ceiling). ROOT: the episode register interpolant WIDENS both
bands toward the climax (the entry planner's register_target narrows) with NO non-overlap floor, so at
high tension they overlapped. Fixed at three sources, all mirroring existing crossing (#0318) machinery:
episode_planner_register._separate_overlapping_registers (non-overlap floor, dual of the proximity
coupling, S10 sibling); solver_pair prunes the bare-unison DP vertical (keyboard-scoped); certified
clears_unison gate (exchange + arpeggio). duetto organ 42: 40 errors down to 4 (unison 32 to 0, leap
2 to 0). Cross-genre sweep clean: duetto organ 41 5 to 3, 43 13 to 9; invention 1000 2 to 2, 1001 9 to 7,
1002 10 to 2. 136 targeted tests pass; lawcheck clean; episode_planner.md step-7 doc-drift corrected.
Texture is ear-gated (E010) -- the collapse is gone; whether the wider separation sounds right is the
operator's audition.

3. FORK 1 (the residual 4 chord_not_stated) is the #0314 fall-through-chord-statement problem, isolated
and now the ONLY remaining fault class. The certified developments state their chords (the
_states_grid_chords gate); the reps that fall through to the joint solve do not. Both safe levers are
exhausted: a joint-solve chord veto is L030-risky (#0314 UPDATE 11/15 proved it no-ops or forces
rejects), and extending the corpus-warranted third-omissible exemption from free tails to fast episode
figuration (Bach omits the 2-voice third 11-18% in fast windows) is a Tier-1 normative change reserved
to the operator (the #0314 UPDATE 21-22 precedent). Held for his ruling.

Separate PRE-EXISTING defect found: duetto organ seed 40 crashes on a D008 overlapping-notes invariant
in voice 1 at the bar-10 seam (fails identically at HEAD before this work). Flagged as its own task.
