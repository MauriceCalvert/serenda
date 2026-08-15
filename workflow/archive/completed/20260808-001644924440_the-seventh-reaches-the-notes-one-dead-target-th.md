## 2026-08-08 (00:16) — The seventh reaches the notes: one dead target, three live defects

Unit: teach the spun engine's strong-beat snap the seventh. Landed as THREE commits on s/vm.

    1326bd8f  fix(spelling)  _revert_augmented_seconds had TWO proxies
    8400bc97  fix(checker)   modal mixture is a WARRANT
    8f6b4b57  feat(realizer) the strong-beat snap takes the CHORD's own rungs

THE BRIEF NAMED A DEAD FUNCTION. S11.7a sent this at `rotation_anchors`. A prelude cell spans
the whole bar, so spin_bar_figure tiles ONCE per bar, the rotation index never advances, and
only anchors[0] -- the opening, which the same section forbids re-ranking -- is ever read.
device_schedule_cells.py had recorded that two days earlier: "inert in every bar of every
piece". The live triad assumption was _snap_to_chord_tone next door, snapping every strong beat
to {0, 2, 4}. The cell (2, 2, 1) opens on the third and walks to offsets [2, 4, 6, 7]: offset 6
IS the seventh, it lands on beat 3, and the snap deleted it in every bar. 12 body faults, one
cause. Recorded as "correct target, wrong time" -- rotation_anchors goes live once the ranked
draw lands, so the analysis is rescheduled, not deleted.

THEN TWO DEFECTS UNDERNEATH IT, both the raise-only proxy S10.3 already knew about, in two
consumers nobody had counted. `_revert_augmented_seconds` used `out != midis` for "was raised"
(a lowering satisfies it) AND `gap == 3` for "is an augmented second" (a minor third is too);
G-Bb and C-Eb were reverted as a result. `_pitch_is_licit` had no lowered warrant, so every
mixture note was `unwarranted_chromatic` -- and `_check_cross_relations` emitted a WRONG fault,
reporting Bb-against-A while missing the real Bb-against-B. A fourth branch, "neither diatonic
nor a raised diatonic", is provably unreachable; deleted and its emptiness pinned by test.

The flat side had been eaten IN THE FIGURE VOICE since the lowering channel went live -- 4 of
the 7 notes the spelling fix alone moves. distinct_pcs never noticed: 11 before and after. So
the ceiling's "first real chromaticism, inside Bach's band" stands as a COUNT while the content
behind it was thinner than recorded. That is the oracle table's entry-2 caveat working, not
failing, and it is now written beside the number.

RESULT, prelude/C/1000 against the HEAD baseline. 29 -> 9 faults; chord_not_stated 21 -> 6 with
EVERY residual at offset 36+ in the cadence tail, so the spun body is clean; unwarranted_chromatic
5 -> 0 (those five were mixture all along and were never faults); 264 notes and 40 bars unchanged;
distinct_pcs 11. Six genres byte-identical, and their fault counts identical kind by kind -- none
declares a lowering, so the finding is BOUNDED to genres that use mixture.

Dashboard vs Bach's preludes band (43 movements, 4/4): shape_ratio 0.3611 -> 0.5000 INTO band;
recurrent_bars 0.8 -> 0.725 with bar-pair recalls 77 -> 34; ambitus_spread 3.437 -> 2.691 OUT of
band -- the one regression, hypothesis recorded (beat 3 sits a step lower than the root octave it
used to snap to) and NOT explained away.

TWO METHOD RESULTS WORTH MORE THAN THE CODE. A wrong FALSIFIER is worse than a wrong fact: the
prediction "if a triad bar moves, the derivation is wrong" would have condemned a correct change,
because bar 18 is a triad, it moved, and only its SUPPORT moved. And FAULT TEXT IS EVIDENCE ABOUT
FAULTS, NEVER ABOUT COVERAGE -- scoping off the fault list samples a population selected by the
property under test, so the claim cannot come out false.

Also cost three wasted sweeps: an editable .pth pins imports to the worktree, so composing from a
git-archive copy silently runs the EDITED code and reports byte identity everywhere. Only
PYTHONPATH at the archive works, and __file__ must be probed before the sweep is trusted.

Bob NOT run: this is a correctness repair that makes the planned harmony audible, not the ceiling's
finished musical result. Next: the ranked cell draw (operator-ruled), then rotation_anchors.
