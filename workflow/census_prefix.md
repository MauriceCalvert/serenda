# Pre-fix fault census (ground truth, current HEAD 36e99b6, worktree)
# Verified 2026-06-16. Onsets are in BAR units; bar tag = floor(o2)+1.

## bias 0 (gesture_pool_bias: 0, override)
- C_42 : 1 err  29.2 stretto  parallel octave/unisons 28->113/4: 69/69 -> 72/72
         => Entry bar 27 C statement... actually the STRETTO-class overlap. Layer 2.
- C_7  : 0
- C_13 : 0
- Am_99: 0
- Am_2026: 0

## bias 0.5 (committed default)
- C_42 : 1 err  9.2  EPISODE FIGURATION  72/72 -> 59/71 (filled_third_up @bar9)  Layer 1
- C_7  : 0
- C_13 : 0
- Am_99: 2 err  8.4 fifths 64/57->62/55 ; 10.1 fifths 67/60->59/52  EPISODE FIG  Layer 1
- Am_2026: 1 err 19.1 octave/unisons 57/69->64/76  EPISODE FIG  Layer 1

## CORRECTIONS to handoff prose census:
- handoff said bias0.5 C_42 = 29.2 (stretto). REALITY: bias0.5 C_42 = bar 9 episode
  figuration (the gesture pool changes the subject; bar27 is a statement, no stretto).
- The 29.2 stretto fault is a BIAS-0 phenomenon for C_42.
- Layer 3 (#0028 CS coupling) produces NO hard fault in this batch: generate()
  drops the gesture for a plain subject, so the rendered piece is clean. Layer 3 is
  verified by gesture re-audition (gestures actually render), not by batch fault count.

## Targets to clear (with NO new faults, C_7/C_13 stay 0 both biases):
- Layer 1 figuration: Am_99 8.4/10.1, Am_2026 19.1, C_42 bar9  (all bias 0.5)
- Layer 2 stretto   : C_42 29.2  (bias 0)
- Layer 3 CS couple : gestures render in re-audition (sweep), no batch regression
