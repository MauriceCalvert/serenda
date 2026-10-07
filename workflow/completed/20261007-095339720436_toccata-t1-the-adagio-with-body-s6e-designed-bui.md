## 2026-10-07 (09:53) — toccata T1: the Adagio with body (S6e) -- designed, built, hard stop at the second compose

Toccata T1, the Adagio's body (toccata.md S6e). Worktree serenda-wt\toccata, UNCOMMITTED.

- His ear on the five renders recorded in S6d.7: the free line passes when fast (D/1004 and Dm/1002 drew the 911 row,
  in 32nds); the Adagio after it is "weak and lacks body"; D/1004 is his reference.
- Study: a new `support` report in tools/toccata_t1_study.py.
  - Bach's three openings attack 5.8-11 times a bar under the runner, inner parts 3.8-5.0, moving mostly by step.
  - T1's support attacks 2.2-2.5 times a bar, inner parts 0.8-1.0, only leaping.
  - Bach's runner beat heads are chord tones at 30/38 beats; its apex falls mid-span in 911 and 910.
  - Mined into t1.yaml as inner_value, runner_apex_at and runner_start_height. The free_line and handover rows are
    byte-identical.
- Design S6e: four parts on harpsichord4_hands (a walking tenor, a holding alto, the bass); the runner above the alto
  with chord-tone beat heads under a planned apex; the checker's own parallel and reach predicates. One critique
  round: 1 FATAL (the per-line close at four parts) and 9 MAJORs, all folded (S6e.4).
- Verification on D/1004: the sweep is note-identical, as predicted.
  - Compose 1: the runner looped a beat (literal_repeat), and the texture reached 4.25 attacks a bar against the
    predicted 10-12. Both were corrected in the design.
  - Compose 2: refused. The alto leapt a seventh to escape parallel fifths over V/V, the runner's window shrank to
    79-84, and the runner search exhausted its budget.
- HARD STOP (second recompose, follow-on fault). Nothing rendered or delivered. Diagnosis and the next design in
  S6e.5: bound the holding parts' moves (measure Bach's inner leap sizes first), the raised-third inner option, and a
  guaranteed octave of runner window.
- Owed to the operator: whether to fix the hand-over stutter, which is in D/1004's own line, and whether the 913 row
  should run in 32nds.
