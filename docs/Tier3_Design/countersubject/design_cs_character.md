# The countersubject as a line: rhythm that answers, a stepwise shape (design + prediction)

Session nvoice-remaining, 2026-10-04. Operator: "if i play the 2nd voice solo, there's no melody, no rhythm, it's
just notes that aren't dissonant with the lead voice. that's the issue" -- and his go for: replace the reward for
every rhythm change with a rhythmic identity, add a melodic shape, re-sweep (1-bar frames; 1-bar subjects kept).

The [meter-agnostic sweep](../subject_search_meterless.md) favours a recurring
melodic contour over a recurring rhythmic cell in its solved countersubjects.

## 1. Measured (scratchpad `cs_character.py`; crotchet beats; medians, apex = mean)

Bach: the mined countersubject windows (`analysis.device.extract_countersubject`: inventions, sinfonias, WTC
fugues, the first voice against the answer), over their FIRST BAR (our countersubjects are one bar long).

| | rhythm changes / step | beats whose cell recurs | distinct cells / beat | contrast beats | lockstep beats | stepwise | apex inside |
|---|---|---|---|---|---|---|---|
| Bach, first bar (n=29) | 0.22 | 0.50 | 0.75 | 0.25 | 0.00 | 0.79 | 0.86 |
| Bach, whole window (n=31) | 0.32 | 0.75 | 0.50 | 0.36 | 0.12 | 0.77 | 0.81 |
| ours 1-bar 2v cs1 (n=580) | 0.71 | 0.00 | 1.00 | 0.25 | 0.00 | 0.60 | 0.52 |
| ours 1-bar 3v cs1 (n=397) | 0.71 | 0.00 | 1.00 | 0.25 | 0.00 | 0.67 | 0.52 |
| ours 1-bar 2v LINE frame (n=508) | 0.44 | 0.50 | 0.75 | 0.25 | 0.25 | 0.83 | 0.52 |

Our invertible countersubjects never repeat a beat's rhythm (every beat a new cell), change note value three times
as often as Bach's, step a fifth less often, and peak at an end as often as inside.

## 2. Root (the code)

1. The RHYTHM is a per-note weighted draw from a pooled note-value mix (`rhythm_draw.draw_closing_durations` over
   `CS_NOTE_VALUE_SHARE`, the corpus "bass" mix across five composers), pinned before the pitches are solved
   (`solve_complex.solve_frozen_subject`, `solve_layered`). Independent draws per note cannot form a cell.
2. The PITCHES take a "bass" profile (`objective_attack.W_STEP/W_LEAP` = 25/25, modelled on corpus bass motion,
   35% step) -- but a countersubject is a line, and Bach's step 79% of the time.
3. Nothing prices the shape (a peak inside the line). The survivor rank's late tie-break `cs_rhythm_life` rewards
   every rhythm change (`RHYTHM_VARIETY_WEIGHT`, ruling 2026-07-20) -- the identity-less line, not the cell.
4. The LINE frames' builder (`cs_build_rhythm.draw_rhythm`) already draws Bach's way -- per beat, attacks from the
   mine's row for the SUBJECT's attacks in that beat, the 16th pattern from the mine -- and lands on Bach's
   recurrence (0.50); it alone locksteps more than Bach (0.25 against 0.00).

## 3. Design (AS BUILT, after the one critique round and its fold)

1. **The answering rhythm.** The invertible frames' countersubjects (CS1 in `solve_complex`, CS2 in `solve_layered`)
   take their rhythm from `counterpoint.rhythm_answer.countersubject_durations`, which on a CROTCHET beat calls the
   line builder's answering draw `cs_build_rhythm.draw_rhythm` (per beat: the attack count from the mine's row for
   the subject's attacks in that beat, the 16th pattern from the mine), converted to durations (a held beat extends
   the note before it; the close as before: struck with the subject's last note and held). The countersubject
   window no longer shapes the values (the mine fixes them); a draw whose held note outlasts the countersubject's
   sustain cap (`close_cap_cells` over the bass window) is infeasible and skipped like any other.
2. **Crotchet scope (fold).** The mine records the crotchet beat only. A frame on another beat (an imported 6/8,
   3/8 or 2/2 subject through `subject_dcp_bridge`) keeps the pooled per-note draw (`rhythm_draw`) unchanged.
3. **No lockstep.** A beat never takes the SUBJECT's own 16th pattern where the mine offers another, and an attack
   count whose every pattern is taken is passed over where the row offers another (the mine's only four-attack beat
   is four 16ths: against a running subject it is lockstep). A keyword (`avoid=`), so the line frames' draw is
   byte-identical (not re-swept).
4. **CS2 answers CS1 too (fold).** CS2's draw avoids CS1's beat patterns as well as the subject's: without it the
   two countersubjects of a 3v triple could lockstep each other.
5. **The countersubject's own pitch profile (fold).** Not the bass pair re-weighted: the library countersubject
   takes `W_CS_STEP 35 / W_CS_LEAP 15` (trial-calibrated toward Bach's 0.79 stepwise; the soprano 40/10 gave 0.94),
   while the bass pair `W_STEP/W_LEAP` stays for the compose-time episode scorer (`objective_realised`), which
   imports it. Only `solve_complex` and `solve_layered` reach the objective in production (`solve_best` is a test
   probe), so no other frame moves.
6. **Shape (built, not deferred).** Measured after 1-5 the peak stayed at an end too often, so the profile prices it
   once per line: `W_CS_APEX_INSIDE 60` (a note strictly above both its first and its last) and `W_CS_WIDE 60` (an
   ambitus past a third: the subject ledger's `within_a_third`, which our CS2 hit at 0.21 against Bach's
   countersubjects' 0.03-0.06, scratchpad `cs_ledger.py`).
7. **The survivor tie-break change is DROPPED as inert.** Rewarding recurring beats instead of every change in
   `cs_rhythm_life` measured inert on the trial, so it was not built: `RHYTHM_VARIETY_WEIGHT` and `cs_rhythm_life`
   are unchanged.
8. **Diagnostic (log only, byte-identical).** `weave.weave_role_census` and one INFO line in
   `weave_realise.realise_notes` give each part's share of sounding time by source (entry S / entry CS / episode /
   dwell / free / stamp) -- the measurement behind the noodling diagnosis (`design_fortspinnung.md`).

## 4. Prediction (registered before the trial sweep, the same seeds before and after, 1-bar 2v)

- CS1 rhythm changes / step 0.71 -> 0.25-0.45; recurring beats 0.00 -> >= 0.40; lockstep <= 0.10; stepwise
  0.60 -> 0.70-0.85; apex inside rises (no target until measured).
- Row yield (survivors per seed) falls by at most a third; grail rows still found.
- Then the full re-sweep of 4-4_1bar_bar_2v and 4-4_1bar_bar_3v (the 3v layers CS2 on the 2v frame's CS1), promote
  (published pins kept by the pin store), and compose organ trio / fugue4 / invention samples: 0 errors, Bob, then
  his ear. Every piece on the 1-bar frames moves (inventions, duetto, sinfonia, trio sonata, organ trio, fugue4).
- Hard stops: a frame whose yield collapses (under half); grail rows gone from a frame that had them.

## 5. Results (2026-10-04)

| countersubject | rhythm changes/step | beats whose cell recurs | stepwise | peak inside | lockstep |
|---|---|---|---|---|---|
| Bach, first bar (mined CS windows, n=29) | 0.22 | 0.50 | 0.79 | 0.86 | 0.00 |
| old library CS1 | 0.71 | 0.00 | 0.60-0.67 | 0.52 | 0.00 |
| new CS1 / CS2 (short sweep) | 0.50 / 0.56 | 0.50 / 0.50 | 0.78 / 0.80 | 0.84 / 0.85 | 0.00 (with S; CS2 with CS1 0.00) |

- Prediction met on recurrence, stepwise, lockstep and the peak; rhythm changes per step fell 0.71 -> 0.50, short of
  the predicted 0.25-0.45 and still above Bach's 0.22 -- a known residue (the mine's per-beat draw re-chooses each
  beat's pattern; Bach repeats a cell across beats more than a per-beat draw does).
- Yield: grails on a trial 10 -> 4 per 8 seeds (small sample); the SHORT re-sweep (16 seeds, his ruling "a very short
  sweep, just enough to get a handful of prizes") found 2v 503 rows / 9 grails, 3v 301 admitted / 6 grails. No hard
  stop fired.
- Composes on the short library: organ_trio C 1/2/5/6, fugue4 C 1-3, Dm 3, Dm 5, trio_sonata C 2, sinfonia C 1 --
  all 0 errors.
- His ear (renders `d:\downloads\serenda\OCS_C_{1,2,5,6}_new_countersubjects_20261004`): *"vast improvement, i now
  hear each voice, we're on the right track."*
- The short-sweep library is NOT landed: the full re-sweep (`tools\dcp\dcp_resweep_all.cmd` steps 1 and 6, `--seeds
  100`, 16 workers) lands the data at the end of the refinement. The code lands now; master's library keeps its old
  countersubjects until then (a compose on master reads them unchanged).
- What remains is not the countersubject: ~3/4 of every part's time is episode, dwell, free and stamp material
  (role census), and that is where Bob still hears noodling -- `design_fortspinnung.md`.
