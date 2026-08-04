## 2026-08-03 (18:43) — The marching bar's home outranks continuity, and Bob condemns both slices for the same two things

## The register change (landed in this worktree, uncommitted)

`_seated_root` ranked leashed octave seats `(|m-prev|, |m-home|, m)` -- continuity first. It now
takes a `marching` flag (`spec.spun_develop is not None`) and for a marching bar ranks
`(|m-home|, |m-prev|, m)`.

ROOT CAUSE, and it is NOT what the session brief hypothesised. The brief carried the C/1003
`physical_leap` (53->79, 26 st) as a carrier-swap defect and pointed at the role-vs-voice keying of
the `prev` chain. Traced and refuted: "at 22" in the checker log is an ONSET, 0-based whole bars, so
the fault is the bar22/bar23 seam, and bars 21-23 are ONE soprano-led `D.sequence.down` block with
`develop=descend`. Not a swap. In that piece the leash collapses to a singleton at all nine in-block
swaps, so the role-keyed chain contributed nothing at all.

What it actually is: continuity was derived against an in-place `state` seat, where a bar's head and
close sit in the same register. A `develop` bar MARCHES -- its close is up to `2*(down+cushion)`
semitones below its head -- so a chain threaded through HEADS optimises a quantity
`piece_checker_geometry` never reads (it measures the previous bar's CLOSE against this bar's head).
At b22 seats 69 and 81 both sat inside the leash of a descend home of 76; prev-proximity took 69 by
two semitones; the bar marched to 53; b23's root admitted only 79. 69 is the exact octave
`_DEVELOP_HOME_LIFT` exists to keep a descend span out of, so the greedy tie-break was defeating the
register statement made one line earlier.

REFUTED alternative, recorded so it is not re-derived: "compare against the previous bar's CLOSE
instead of its head". b21 closes at 65 and |69-65| = 4 beats |81-65| = 16, so it takes the low
octave HARDER. Head-versus-close is a true observation and it does not yield a rule.

MEASURED. invention_schedule Am+C seeds 1000-1005: errors 1 -> 0, warnings 2 -> 2, note counts
identical, no new fault LINE anywhere (diffed as sets, not counts, by two independent harnesses).
Three planned bars move in 356, all `descend`. The whole prelude family is byte-identical and that is
proved structurally, not sampled: two octave-spaced seats both inside a leash of 7 needs the lower
seat in a 3-semitone window of 12, and no develop bar in any of the six prelude genres has two.

BOB -> CHAZ. Bob, blind, was SILENT at the seam the change fixed -- his register audit enumerates
every upward leap of a ninth or wider in C/1003 and a 26-semitone break would have topped it -- and
independently PRAISED one of the three moved bars (C/1001 b29, one of only two passages he commends
in that piece). Chaz: architecturally sound, land it.

TEST BATTERY WAS RED BEFORE THIS WORK AND IS NOW GREEN. `tests/figure_register_trajectory_test.py`
was 10 passed / 3 failed on master, and all three reds were ANTI-VACUITY GUARDS reporting a decayed
fixture: `prelude_fortspinnung` 1001/C no longer plans a single develop span and offers the leash no
choice on any of its 26 spun bars. So the checks that read the ranking and the develop lift were
proving nothing. Fixture widened per their own instruction ("widen the fixture rather than the
leash") to a measured third piece, `invention_schedule` D/1010: 22 spun bars, develop values
{None, ascend, descend}, two-seat bars at 16/17 (in place) and 26 (marching). Now 18 passed. The new
`check_a_marching_bar_prefers_its_home_over_continuity` carries an `assert disagreed` guard so it
fails if the reversal is deleted. Also corrected: the test module docstring named a load-bearing
check that has never existed in the file, and asserted a metric claim the module under test
explicitly disclaims.

NOT DONE, DELIBERATELY -- the per-VOICE prev chain, and it is the operator's call. Bach is decisive
(50 two-actuator movements, 618 hand changes: paired, the incoming hand's displacement from ITSELF
is smaller in 95.5%, median gap 13 st, and the octave-FOLD of the per-role gap sits at chance, so he
does not octave-relate the incoming hand to the outgoing seat -- which is exactly what `_seated_root`
computes). But built and measured it moves ZERO faults and 19 of 356 planned bars, every one
fig_voice 1, every one exactly -12: a systematic octave-DOWN of the bass figure (Am/1001 bass mean
50.9 -> 44.7; prelude_imitative to A2/B2). That is the direction the module's own table says we
already over-drift. Correct in principle, no checker benefit, ear-gated in the one direction the ear
has ruled on twice. Recorded in the module docstring so it is not re-derived a third time.

Also recorded there: any statistic about "the figure's register" that spans a carrier swap measures
the wrong object. The two hands sit a median 21.00 st apart at EVERY barline (P(gap>=12) = 0.994), so
a per-role reading reports that gap once per exchange -- which is the whole of the "23-semitone
lurch" and of the 44.1% per-role octave-event rate.

## The preludes pipeline, run for the first time

Operator: the preludes were mined and the five genres repointed at f7c46621, but the evaluation half
of the pipeline never ran on them -- the log entry records only a bar-count compose.

Composed all five genres, C seeds 1000/1001/1002 and Am seeds 1000/1001. 0 errors throughout.

BOB, BLIND, ON FOUR OF THEM: all four "No, not fit to put in front of a listener." And his reads of
the PRELUDES and of the INVENTIONS name the same two things, which is the finding:

1. NO CHROMATICISM AT ALL. 1,307 notes / 72 bars / seven pitch classes with not one accidental
   (prelude); 552 notes / 31 bars, not one (invention). No applied dominant, no tonicisation, no
   modulation. Bob, who was told nothing: "Give this figure -- and it IS a good figure -- somewhere
   chromatic to go, and the repetition problem [...]". That is the harmonic_grammar_campaign's
   diagnosis reached from the ear instead of from the corpus statistics.

2. VERBATIM BAR DUPLICATION, AND NO CHECKER SEES IT. Verified independently of Bob:
   prelude_fortspinnung C/1002 has 29 of 72 bars (40%) note-for-note identical to another bar,
   including THREE groups of three -- bars 8=52=56, 19=31=47, 23=43=67. C/1000 has 4=8=16. The
   invention has 7 duplicate bars. All of it passes with 0 errors, and correctly so:
   `_check_literal_repeats` delegates to `find_loops`, which scans for a cell repeated 3+ times IN A
   ROW. These are SCATTERED reprises -- bar 8 returning at 52 and 56. The checker meets its spec; the
   ruling it does not cover is "no reprises", which has no checker at all.

GENRE IDENTITY, corrected mid-session by the operator. The seed-variance work HOLDS: same genre,
different seed shares only 2-3 identical bars of 42-72, with different lengths. Genre variance is a
separate axis and only ONE pair is broken: at C/1002 prelude_fortspinnung and prelude_imitative share
54 of 56 distinct bars, and they differ by ~15 lines of ~730 at every seed and key measured.
prelude_solo collides with fortspinnung only at seed 1000 (both keys); prelude_figural is properly
distinct from everything. Consistent with the affects: Sehnsucht (step 0.50 / leap 9) and Stolz
(0.55 / 9) are near-neighbours, Freude (0.70 / 7) is far. Before f7c46621 the five genres pointed at
five separate mined grammars; they now share one, so `default_affect` carries all the
differentiation. `archetype_bias_refinement` is in 8 affect files and specified in
Tier1_Normative/definitions.md:837 and grammar.md:234 with NO code consumer anywhere; Sehnsucht
declares notes_per_bar [2,3] against Stolz's [5,7] and both render ~17/bar. Full reach analysis
outstanding.
