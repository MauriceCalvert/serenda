## 2026-09-21 (09:44) — Blind Bob: there is no figure -- and 42 distinct contours in 42 bars says he is right

Three sections of the rules layer in a row had ended *"nothing here has been heard"*. So an
error-clean piece was composed off this branch and read blind: seed 1006, 42 bars, 659 notes, **0
errors, 0 warnings**, 10 pitch classes. Bob refused it, and named one fault above all the rest:

> **There is no figure.** Bars 1-41 never restate a shape. [...] the piece has no memory, no
> argument, and no reason to be forty-one bars long rather than ten or a hundred.

**He is right, and the number is categorical.** Each bar reduced to its interval SIGNS:

| | bars | notes/bar | distinct contours | commonest contour's share |
|---|---|---|---|---|
| ours, seed 1006 | 42 | 16 | **42 / 42** | **0.024** -- one bar |
| ours, seed 1001 | 88 | 12 | 87 / 88 | 0.023 |
| BWV 1007 | 42 | 16 | 28 / 42 | **0.238** -- ten bars |
| BWV 1009 | 88 | 12 | 37 / 88 | **0.182** -- sixteen bars |
| BWV 1010 | 91 | 8 | 25 / 91 | **0.604** -- fifty-five bars |

The first two rows are MATCHED to the third and fourth on both bar count and notes per bar, so it is
not an artefact of contour length. At 42 bars of 16 notes Bach reuses his commonest contour ten times
and we reuse ours never.

**The root is the fault S9 was given to fix, one level down.** `line_cells.yaml` is a MARGINAL --
"per (phase type, bar position), how often the FAMILY wrote each shape there" -- and every window
draws from it independently. That reproduces the family's average bar and destroys the one thing that
made each source a piece: Bach picked a figure and held it. Six preludes are six decisions, not a
sample. Filed **#0513**.

**CONSEQUENCE FOR S5, which is the next build item.** S21.9's synthesis -- keep the cell as the
generator, make the strands WEIGHTS on it rather than targets -- is about the strands and does not
address this. A weighted chain over an unheld figure still writes a different figure in every bar.
S5 is necessary and NOT sufficient; its missing half is a drawn figure the piece holds. The build
order and S11 both now say so, so the next session does not discover it at the end.

**ONE OF BOB'S CLAIMS WAS CHECKED AND DID NOT SURVIVE.** He reports at high confidence that bars 15
and 38-41 are unplayable -- adjacent semiquavers two octaves apart, "the hand cannot be in two
positions at once" -- which looked exactly like the ear-check the `max_leap` excision (operator,
2026-08-31) left owed. Measured before being believed: **Bach writes the same geometry.** His largest
adjacent leap is 27 semitones (BWV 1010) against our 29, and his over-a-twelfth share runs to 0.034
against our 0.029 -- ours sits INSIDE the family range. No case to reinstate a physical leap ceiling
on this evidence; the excision's owed ear-check reads asked-and-answered. What Bob is probably
hearing is WHERE our leaps fall, bunched at a climax he separately calls "simply abandoned".

Also measured, as the baseline nobody had: `cello_prelude` composes **6 of 7 seeds error-clean**
(1000 is the bad one, `literal_repeat` bar 40), and 2 of 6 carry `monotone_pitch_field` -- 9 pitch
classes in 42 bars, which is the exact fault R10's devices exist to fix and they are not yet on the
compose path.
