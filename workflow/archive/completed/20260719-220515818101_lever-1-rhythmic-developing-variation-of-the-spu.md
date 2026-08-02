## 2026-07-19 (22:05) — Lever 1: rhythmic developing-variation of the spun figure (elaboration_rhetoric #4)

Operator critique of the fortspinnung audition: "not bad but terribly predictable" + pointed to
docs/Tier5_Guides/elaboration_rhetoric.md. Diagnosis: the composer works at the TOKEN level only
(tiles ONE cell at one speed through every bar); it is absent at the phrase/surface level where the
guide says music is made (developing variation, textural contrast, harmonic enrichment). Operator
wants "all 3" levers. This entry = lever 1 (rhythmic).

Corpus grounding (bach.db via analysis/io/corpus_reader): real Bach fortspinnung does NOT tile one
rhythm. BWV 888 shows a near-regular `s e s s e s s e` (an 8th-note breath ~every 3rd bar among 16th
bars); BWV 860 alternates busy 32nd bars with calm 8th bars and ends on a solo whole note; BWV 925/928
churn 32nd/16th/8th/quarter and decelerate into cadences.

Fix: the figure BREATHES. New src/figuration/spun_elaboration.py::bar_rhythm_cell augments the cell
(durations x2 -> 8ths, INTERVALS untouched = developing variation, not a new motif) on every
_RELIEF_PERIOD-th (3rd) bar; other bars keep the base 16ths. Applied per bar in
figuration_spun_gesture._bar_fig_notes, GATED by a new FigurationSpec.elaborate flag (device_isa sets
it True on spun specs). Non-elaborate spans (wtc_prelude/prelude_arch) are BYTE-IDENTICAL -- the
ear-approved piece is untouched. The augment scales only durations, so the 0163 seat gate (reserves
the cell REACH) is unaffected.

Confirmed: seed 1007/C --bars 30 elaborate -> 30 bars, 477 notes, 0 error/0 warning; per-bar figure
density now varies 16/13/8/4 (was flat ~16), relief bars consistently drop to 8ths; still travels
C->G->D->C. Tests: tests/spun_figure_elaboration_test.py (3 falsifiable: running bar keeps base
rhythm / relief bar augments keeping intervals / elaborate piece varies density). Regression: 50
device_schedule/seat/length/spun/prelude_arch tests green. lawcheck clean except pre-existing module
M008s (domain_plan 84 [+1 field], figuration_spun_cell 190 [no net change from me]).

Audition (elaborate 30-bar) delivered to d:\downloads\prelude_fortspinnung_C_1007\ (re-rendered after
a UI crash orphaned a headless REAPER holding the FLAC lock -- killed PID + re-rendered clean 8.8MB).
Bob: the running ribbon is broken by 8th-note breaths; less mechanical, 0 faults. Honest caveat: the
relief is strictly periodic (every 3rd bar) = a mild new predictability; rhythm alone won't fully
cure it -- levers 2 (textural contrast) + 3 (harmonic enrichment) are next.

NOTE: master advanced 4 commits since my branch base d0310e9 (incl d89cab8 episode work); my branch
replays clean on rebase at integration. NOT committed/merged (ear-gated).
