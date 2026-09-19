## 2026-09-19 (15:25) — Fingerprints S1: Step 0 measured -- the far point does not attract entry piles

Session S1 of the algorithmic-fingerprints campaign (docs/Tier4_Specs/fingerprints_s0_measure.md).
Seven measuring tools, eight shared modules, four slices re-mined on the 2026-09-17 corpus, and
the eleven Step 0 items answered (9 and 11 stay with W7 and W5). No engine code; no compose.

WHAT WAS BUILT
  src/analysis/io/     tool_args.py, mined_report.py, movement_voices.py (+ two helpers on
                       mined_slice.py)
  src/analysis/form/   journey_stations.py, beat_grid.py, sample_spread.py, subject_span.py,
                       entry_population.py, entry_spacing.py, entry_spacing_report.py,
                       episode_material.py
  src/analysis/harmony/ beat_verticals.py, cadence_hygiene.py (+ cadence_mine_report.py made
                       slice-neutral)
  src/analysis/device/ detect_seq_runs.py (the sequence search, floor parameterised)
  src/theory/          fifths.py (the tree's one circle-of-fifths arithmetic; climax_placement
                       becomes its key-name wrapper)
  tools/               mine_subject_length, mine_entry_spacing, mine_beat_verticals,
                       mine_interior_cadence, mine_sequence_spans, mine_episode_material,
                       mine_walk_panels. mine_prelude_cadence deleted (superseded).

THE FINDING THAT MATTERS
  Bach's entry piles are an EXPOSITION phenomenon and the far point does not attract them.
  Across inventions, duetti and sinfonias, 2 of 43 piles sit at the far point -- against ~3.4
  expected at that station's own share of the bars -- while the exposition holds 27 of 43 on
  12% of the bars. BWV 802's piles at bars 18-21 and 46-49, the charter's own warrant for
  "the far point places a pile", are reproduced exactly by the tool and both sit at the
  MIDDLE station. That refutes W1's entry-cause law and W2's pile placement on Bach's data.
  A second instrument says the same thing: across all four slices the far point earns four
  interior cadences.

FOUR MORE REFUTATIONS, ALL ON THE NUMBERS
  * The prelude slice is 102/102, not 97/96: the cello-suite split put BWV 1007-1012 into
    --genre prelude --max-actuators 4. Nothing was dropped.
  * The prelude interior-cadence mix changed with the rebuild: over the SAME 96 works, 338
    rows at PAC 7.4% became 462 at PAC 32.3%, every old row surviving. interior_cadence_
    confirmation.md S5's mapping rests on the superseded mix; W3 re-derives.
  * The onset subject-length method measures 3 of 4 duetti and 0 of 15 sinfonias (a sinfonia's
    low actuator sounds at offset 0; BWV 802's top voice rests under its answer). A second
    instrument -- the corpus's head-to-answer distance -- was built; it agrees EXACTLY with the
    first on all six inventions the first can measure, and answers item 8: the duetti's
    subjects are 6 / 17.25 / 2.125 / 8 bars.
  * "in_sequence at a two-bar floor" saturates (all twelve of BWV 772's exact entries), so both
    T2 and T4's hygiene read the DETECT floor of 3.

W4's CEILING, MEASURED
  Bach sounds a beat-level octave on ~10% of an invention's sounding beats (p90 13.6%), and
  reaches a second one a beat later with the voices MOVING 11 times in 1,379 consecutive pairs
  (0.8%). Of those moving cases, contrary motion is the commonest in the inventions (7 of 11) --
  the class D013 exempts by design. The `held` class (26) is one sonority, not a fault.
  Per-piece p90 of the moving share: 2.9% inventions, 1.4% duetti, 0.9% preludes.

PREDICTIONS MET
  bars: {1: 4, 2: 2} from the same six inventions; BWV 773's ~2-bar gap string reproduced
  digit for digit; 776/778/779/780/784 at <= 8 exact entries; the mined span_bars unmoved by
  the rebuild; min_bars=3 reproducing the grammar's 21 and 12 sequence runs; the cleaned
  prelude interior count well under 338 (219) at median 1; item 10's tension bands exactly as
  derived. No invention measures zero beat-level octaves.

OUTSTANDING -> OPERATOR
  The six cello preludes now inside the `preludes` slice need a ruling. They are one
  instrument each and they would pool with 96 keyboard works in W3's cadence table; and
  tools/mine_cello_prelude_arc.py reads three prelude artefacts as its KEYBOARD reference, so
  regenerating them would put the cello preludes inside their own comparator. Those three plus
  register_frame.yaml were therefore LEFT on the 2026-08-03 stamp -- visibly stale rather than
  silently contaminated -- and every new artefact names the six in its caveats.

GATE
  169 tests green over the spec's set plus eleven new test files (every core with its
  must-rejects, hand-authored fixtures, no DB, no golden files). 167 more green over the
  schedule and climax suites the two planner-side edits touch. lawcheck --new-only clean over
  48 changed files. M008 measured directly on all 32 new or edited modules: every one under
  the cap, and the grandfathered mine_prelude_break.py shrank 113 -> 109. validate.py: 453
  findings valid. git status data/grammars empty; all four provenance stamps equal the live DB.
  DETECT equivalence proved over all 117 decorated pieces of two slices after the search split.
