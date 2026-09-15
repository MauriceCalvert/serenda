## 2026-09-15 (23:35) — Prelude break plan: analysis of the five seed 1-5 preludes and the break-plan design, adversarially refuted and rewritten

Operator: the five preludes in d:\downloads\serenda\preludes (seeds 1-5, master 1d5d4fbf) are "all cut
from the same cloth and each on its own has little variety, very predictable". Task: analyse, devise a
solution. Output: docs/Tier3_Design/prelude_break_plan.md (this worktree, uncommitted, no code).

ANALYSIS (every number reproduced independently by a facts lens): one bar-figure re-seated once per bar
on a one-root-per-bar walk; the five cells drawn from BWV 598 (pedal exercise, perhaps C.P.E.), 827
(fantasia), 814 (gigue), 530 (trio sonata), 982 (concerto arrangement) -- the corpus-wide pool has 10
prelude cells of 81 and none were drawn; D.trade 15 bars opens all five (D.pedal opener forbidden);
head-contour bars 43-78 %, 4-7 distinct contours and 2-6 bar-rhythms per piece, soprano-led 80-86 % vs
Bach 60.6/26.7/13.6; the climax diminution fires only where the journey leaves home (Bb_1, Bb_3, Eb_5;
F_2 and Bb_4 got none); the companion figure ran in 2/5 and is dropped silently by policy; bar_figures
returns F.subject for every spin bar and the mined figure overlay (scale 342, arpeggio 197, osc 215,
neighbour 320, turn 44, trill 252 cells) is never drawn; the cell_transforms verbs are dead with the
D3-culled prelude_derivation; harmonic_rhythm is inert; D.pedal's bass is drawn walk 93 / drone 7.

CORPUS (motion slice 20, four ideals): the shape is right (monothematic Fortspinnung, journey, one
cadence, terminal collapse); the break IS the form -- 850 terminal seam (64:16 -> 64:32 -> 54:9), 856
staircase (0.0417 -> 16th -> 32nd), 860 swell + migration (86:34 -> 70:85), 865 loosening (homo 0.61 ->
0.30, NOT at the widest compass -- the dossier is wrong on its own digest). Over 20: currency change 10
(6 are one-window flickers; sustained 3-5), migration 7, swell 6, loosening 4, seam 2, flat 4. The 20
fix the alphabet's shape only; rates move up to 2.5x on the 96-piece slice.

DESIGN, first draft -> 5-lens adversarial pass (rulings, code seams, facts, corpus, operator taste;
1.12M subagent tokens) -> partially refuted at 4 of 6 elements -> rewritten. Killed: a citation of
#0344 as proof of half-bar body slots (its 2026-09-05 update retracted that root cause; slots_per_bar
is 1 at every link); a swell that stacked the diminution with the PINNED RISING peer curve (operator
2026-08-15, alternatives-not-a-stack); a "stepped" peer class that does not exist; draw_figure with
authored 70/20/10 weights (a per-bar coin, L029); Tier-2 head spans as cells (detector spans, none
tile their metre); a migration plan that ran into _bass_led_bars' "never outruns" contract and the
soprano-only develop assertion; a loosening onset tilt that R015 makes impossible without a density
fall; the leaping bass on the pedal leg (runner hardcoded F.arpeggio; bass_figure consumed by no
renderer); realize_scale as a route for a derived head (whole-span delegation; pedal companion swap).

DESIGN as it stands: BreakPlan = contract / figure / clock / events at anchors / close, drawn from a
mined alphabet (§5.2 mine with an INDEPENDENT prediction: >= 12/16 event pieces crest in the far-point
key). Group A on existing seams: A1 prelude-provenance pool (46-cell preludes vocabulary; 17 candidates
per common metre, 6 at 3/8, 4 sub-bar cells all 4/4 -- provenance, not sub-bar re-entry) + companion
constrained at source + trace labels; A2 migration as a swap PLAN (contract change named); A3 swell =
today's diminution as a drawn event (a default change, decision 6); A4 seam = peer raised to the
figure's onset cap in the pre-close window; A5 none only on self-carrying contracts. Group B new
machinery: B1 two GENRE LINES (toccata-prelude with spun_leapbass on spun_gesture's second_voice seam;
pedal-prelude with a tonic D.pedal opener, oscillate only if the ear asks); B2 derived companion per
journey phase from cell_transforms verbs; B3 half-bar clock (four new links); B4 staircase (reopens
0330 Lever 3, WONTFIX); B5 loosening measured, not built; B6 walk alignment (forced seams re-place the
climax and reset the swap phase -- exempt the ground). Recommended order: mine -> B1a toccata line
FIRST -> A1 -> A2 -> B2 -> A3/A4/A5 -> B1b -> B3 -> B4 -> B6. Nine operator decisions listed in §5.6,
including whether the 2026-07-21 derivation-tree-with-MEMORY direction is superseded or its own thread.

Not addressed, stated: recall/memory and a second idea; a sub-bar HEAD re-entered on its own clock;
chromaticism; interior confirmation; the length window; the toccata Form; three voices.

No compose run, no test run, no commit. Worktree serenda-wt\prelude-break-plan kept for the operator's
rulings.
