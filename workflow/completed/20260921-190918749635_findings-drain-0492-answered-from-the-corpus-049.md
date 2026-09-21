## 2026-09-21 (19:09) — Findings drain: #0492 answered from the corpus, #0491's repeat rate mined

Unattended drain in `serenda-wt\f0492-solo2` (`s/f0492-solo2` off master `47213309`), findings #0492
and #0491. Both LEFT OPEN; the answer each was blocked on is now in the finding, with the derivation.

**#0492 -- the question is answered and the answer is "the line, not the band".** The gate's band is
not a constant: it is derived at run time from `line_realise.yaml`'s 598-cell opening table at two
standard errors on Bach's own count, so re-deriving it re-derives the same numbers. Measured on 1007
in C over 31,980 composed cells: **0.8026 of them touch one of the two PLANNED anchors**, where Bach's
are conditioned on nothing, and BOTH populations fall outside his band in OPPOSITE directions --
pooled opens on the root 0.3250 against a ceiling of 0.3087, the free residue 0.2291 against a floor
of 0.2362. The leap gate says it with no split at all (a -2 leap lands on a chord tone 0.7749 over
20,218 intervals against [0.7861, 0.8596]). No band was widened and none moved.

**It is 6 red, not the 4 the finding recorded, and BWV 1009 refuses 200 of 200** -- every seed at
window 257, bar 86. That is arithmetic, not drift: 1009 is in 3/4 and its figure window IS its notated
beat, so its 261 windows hold exactly ONE cell each and that cell must contain both anchors and seam to
its neighbours; 1007's half-bar window gives two cells and draws 195 of 200. The step from 102 to 200
is `2c46a9a4` deleting `solo_line_top_reach`, which the weave made unnecessary and the cell path still
needs.

**Fixed at source: five checks were GREEN over a population of zero** and three more died of a
ZeroDivisionError or an IndexError that ships none of the input it rejects. `_draws` now refuses an
empty draw set once, where the population is built. The file goes **6 red to 11 red** and every one of
the five it adds was already broken -- a false green and a bare traceback are the same defect twice.

**#0491 -- Bach's adjacent-repeat rate, mined.** Family BWV 1007/1008/1009, 2283 onsets (exactly the
2283 notes `cells.yaml`'s `whole_cells` counts): **25 repeat links in 2280 = 0.0110**, 13 runs of two,
**6 runs of three, 0 of four or more**. And the WHERE is categorical: **all six three-runs are 1007's,
all on the open A string, all in bars 33-36**; a stopped pitch never sounds three times running, 0 of
2283; 1012's eleven runs of five every one begins on the first onset of a beat. Ours, over seeds
1000-1008 (6709 notes, 8 of 9 error-clean): **0.1657 links per note -- fifteen times**, longest run 14
against his 3, and 106 of our 136 three-runs on a STOPPED pitch, which inverts his one discriminator.

Blind Bob on seed 1002: NOT FIT, and the repeat is his SECOND fault of three, counted at 105 of 658 --
this session's census figure for that seed to the note. His third fault reproduces the mine's "where"
clause from the ear's side. **So the law is not "fewer repeats": a repeat run is a metrically placed
OPEN-STRING figure or it is nothing.** Half of #0491's root is superseded -- `shape_matrices` is the
CELL path's and the cell path no longer composes -- which makes its own conclusion stronger: two
unrelated generators over-draw the repeat for two unrelated reasons, so the constraint belongs in ONE
style law the checker can fail, never in a weight. No weight was nudged.

Both stay open behind the rules layer's **S5** (unbuilt, behind #0513). Commits `11e3b72f`, `c46be8e2`.
lawcheck exit 0 on the one changed `.py`, with explicit paths; validate 489.
