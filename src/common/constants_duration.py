"""The COMPOSITION duration vocabulary -- the note values L006 permits in output.

Composition side only. The corpus-side duration work lives entirely inside
``src/corpus/`` (requantisation_spec 5.1 Decision, 5.2b) and never enters ``src/``:
the two vocabularies are held apart by TREE SEPARATION, not by naming (D5), so no
future editor can reach both from one import. Nothing corpus-shaped belongs here.

Hoisted 2026-07-27 (finding #0195) from ``theory.sg_constants_tables``, which now
re-exports it, and from ``planner.thematic_transform``, whose rival ten-value list
additionally admitted 1/32, 3/32, 3/4 and 1/1 and SNAPPED durations onto them. The
operator ruled (2026-07-27) that the planner narrows to this set rather than L006
widening; the thematic transforms now guard against leaving it instead of snapping
back into it.
"""
from fractions import Fraction

# Every duration reaching a Note must be a member of this set (L006). The floor is the
# DEMISEMIQUAVER, and the composed grid ``output.score_source`` asserts on the way to the
# writers is 1/32 to match. The ceiling is the minim: a longer note reaches the score only as
# a cadential broadening, and those are declared separately as CADENCE_BROADENING_DURATIONS
# (constants_notation), which names itself an addition ON TOP OF this set rather than widening
# it.
#
# **1/32 REINSTATED by operator ruling 2026-08-03**, reversing the 2026-07-27 decision recorded
# below. That ruling narrowed the planner to a 1/16 floor on the grounds that "32nd-level speed
# is ornament-sign / humanisation territory, past the engraving boundary, and is never
# composed". Two things measured since say otherwise:
#
#   * Bach composes them. 7 of the 50 mined head gestures in the live vocabulary carry a 1/32 --
#     including `shared_scalar_4n_001` (1/32 x4) and `shared_scalar_5n_014` (1/32 x5), which are
#     scalar RUNS, not decorations of a main note. They were mined from real scores.
#   * The floor made them unreachable rather than unwritten. The head draw was uniform and
#     `prelude_arch` tiled the drawn rhythm verbatim, so drawing one of the seven aborted the
#     whole compose at `score_source._validate` -- `wtc_prelude` failed on 3 of every 10
#     independent draws, with no diagnostic pointing at the vocabulary. (Both that drawer and
#     `prelude_arch` were deleted at T1; the measurement stands and is why the floor is gone.)
#
# So the floor was not separating score from ornament; it was silently deleting a seventh of the
# mined vocabulary and crashing on the rest. What genuinely separates the two populations is
# unchanged and is measured in `analysis.io.ornament_collapse`: the corpus's sub-score notes run
# {1/48, 1/24, 1/64, 3/64, 1/96} as well as 1/32, and NO on-grid two-pitch alternation of six
# notes or more exists anywhere in the 15 Inventions. Lowering the floor by one dyadic step
# admits the runs and still excludes every non-dyadic ornament value.
VALID_DURATIONS: frozenset[Fraction] = frozenset({
    Fraction(1, 2),   # minim
    Fraction(3, 8),   # dotted crotchet
    Fraction(1, 4),   # crotchet
    Fraction(3, 16),  # dotted quaver
    Fraction(1, 8),   # quaver
    Fraction(1, 16),  # semiquaver
    Fraction(1, 32),  # demisemiquaver
})
# NB the DOTTED semiquaver (3/32) is deliberately still absent. The ruling was "reintroduce
# 1/32", and 3/32 is a separate question: it becomes representable on the finer grid, so a
# dotted-quaver diminution can now reach it, and `planner.thematic_transform`'s guard will keep
# rejecting that until someone rules otherwise. Adding it is a one-line decision to be taken on
# purpose rather than as a side effect of this one.

# The LEGAL GRID: every onset and duration reaching the writers is a whole multiple of this
# (`output.score_source._validate`). It is the note-CARRY legality floor -- the finest value a
# Note may legally hold -- NOT the grid the generator composes on. We accept a 1/32 (a retrieved
# Bach final's demisemiquaver, stamped verbatim, or an explicitly planned written-out ornament). The generator's own
# floor is the coarser 1/16 (GENERATOR_DURATIONS / SLOTS_PER_WHOLE_NOTE). Derived from the
# carry vocabulary rather than stated, so the two can never disagree -- a duration is legal
# exactly when it is in VALID_DURATIONS, and the grid is whatever lattice that set needs.
#
# This is NOT `theory.sg_constants.SLOTS_PER_WHOLE_NOTE`, and the distinction is the whole point
# of hoisting it here. That constant is the SUBJECT GENERATOR's lattice (16), and `score_source`
# used to borrow it for this job. While the two vocabularies had the same floor the conflation
# was invisible; reinstating the demisemiquaver separated them, and doubling the subject lattice
# to follow would have perturbed every subject's rhythm to admit a value no subject may use
# (`CS_MIN_NOTE_DURATION` floors subject and counter-subject at the quaver). The figure
# vocabulary got finer; the subject vocabulary did not.
LEGAL_GRID: Fraction = min(VALID_DURATIONS)

# The GENERATOR vocabulary: what the subject/counter-subject, episode, cadence and realizer
# machinery may CONSTRUCT, as opposed to what may reach a Note. It is the composed vocabulary
# floored at the semiquaver -- the set VALID_DURATIONS itself was until 2026-08-03.
#
# The two are separate because the demisemiquaver was reinstated for the mined FIGURE gestures
# and for explicitly planned written-out ornaments. The subject lattice remains at 1/16.
# Without the split the widening leaks: `subject_generator.transform_catalogue._scale` guards
# diminution by membership alone, so a semiquaver would halve into a legal 1/32 and then fail
# the subject generator's own 1/16 tick lattice at `cell_tables_tick_geometry.frac_to_tick` --
# measured, as `fortspinnung` losing its fault-clean gate.
#
# Every duration here lands on the subject lattice; that is the invariant, and it is asserted
# where the lattice is defined (`theory.sg_constants_tables`) rather than restated here.
GENERATOR_DURATIONS: frozenset[Fraction] = frozenset(
    d for d in sorted(VALID_DURATIONS) if d >= Fraction(1, 16)
)

# The generator's finest note: nothing it CONSTRUCTS is shorter, and every constructed onset and
# duration lies on its lattice.
GENERATOR_FLOOR: Fraction = min(GENERATOR_DURATIONS)

# An episode's free tail -- the run-on -- is a directed PATH (a departure and an arrival), so it
# needs this many notes, each at least GENERATOR_FLOOR: RUN_ON_MIN is the shortest run-on the
# generator can sound. The planner leaves a run-on that is either empty or at least this long
# (`episode.episode_planner_build._fill_schedule`); the tiler refuses anything shorter
# (`episode.render_grids_tile._tiled_tail_grid`). Without the floor a sixteenth-long run-on was
# diminished into 5/128s and the compose refused off the grid (invention C/1019, bar 23).
RUN_ON_NOTES: int = 2
RUN_ON_MIN: Fraction = RUN_ON_NOTES * GENERATOR_FLOOR
