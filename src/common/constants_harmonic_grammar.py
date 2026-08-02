"""The MEASURED bar-to-bar root-motion grammar of Bach's figuration writing.

Every number here was measured on `corpus/canonical.db` (rebuilt 2026-08-02) for the harmonic
grammar campaign (docs/Tier3_Design/harmonic_grammar_campaign.md, rows A3/A5/A6) and
independently re-derived by a second reading before being written down. They carry NORMATIVE
force -- they are the target the figuration path's harmony is authored against -- so they live
here rather than module-private (L002).

They are a CORPUS FACT informing an AUTHORED design, never a learned model: the sampler in
`planner.harmonic_grammar` is an explicit hand-written grammar whose distributions happen to be
measured rather than invented. The corpus-learning postmortem forbids the other thing.

**Slice.** WTC preludes (BWV 846-893, ordinal 1; 49 movements, 2,334 barlines), barlines AWAY
from a cadence (1,976), bar root = the `tHarmony` row sounding at the downbeat. The wider
125-movement prelude slice agrees to within 0.02 on every class, and row A6 established that the
grammar is genre-INVARIANT at this level -- between-slice sd is roughly a QUARTER of within-slice
per-piece sd on every class, and all ten non-prelude slices' marginals fall inside the prelude
slice's own p10..p90 band, 50 containments out of 50. **One grammar, not per-slice grammars.**

**Direction convention.** Motion is `(next_root_pc - root_pc) mod 12` folded into [-5, +6]. So
`+5` is up a fourth, which IS the descending-fifths direction, and `-5` is down a fifth. The
tritone always folds to `+6`.
"""

# The five motion classes, keyed by the absolute folded interval. This is the vocabulary the
# whole grammar speaks; `planner.harmonic_grammar.motion_class` is the only place it is applied.
MOTION_SAME: str = "same"
MOTION_STEP: str = "step"
MOTION_THIRD: str = "third"
MOTION_FIFTH: str = "fifth"
MOTION_TRITONE: str = "tritone"
MOTION_CLASSES: tuple[str, ...] = (
    MOTION_SAME, MOTION_STEP, MOTION_THIRD, MOTION_FIFTH, MOTION_TRITONE)

# |folded semitones| -> class. 0 same, 1-2 step, 3-4 third, 5 fifth, 6 tritone.
MOTION_CLASS_BY_ABS: tuple[str, ...] = (
    MOTION_SAME, MOTION_STEP, MOTION_STEP, MOTION_THIRD, MOTION_THIRD,
    MOTION_FIFTH, MOTION_TRITONE)

# The TARGET marginal, away from cadences (WTC preludes, 1,976 barlines). This is what campaign
# section 4 states as the goal and what the Step 3 check measures a sweep against. Our figuration
# path sits at fifth 0.657 / step 0.059 today -- the whole point of the campaign.
ROOT_MOTION_TARGET: dict[str, float] = {
    MOTION_SAME:    0.147,
    MOTION_STEP:    0.381,
    MOTION_THIRD:   0.241,
    MOTION_FIFTH:   0.178,
    MOTION_TRITONE: 0.053,
}

# P(next class | current class), away from cadences (WTC preludes, 1,841 bigrams).
#
# The load-bearing row is STEP: **P(step | step) = 0.474 against P(fifth | fifth) = 0.239.** A
# step-dominated fabric is SELF-SUSTAINING in Bach and a fifth-dominated one is not, which is the
# single most useful number for killing the cycle -- it says the marginal is not something to be
# imposed bar by bar, it falls out of the transitions.
ROOT_MOTION_TRANSITION: dict[str, dict[str, float]] = {
    MOTION_SAME:    {MOTION_SAME: 0.184, MOTION_STEP: 0.301, MOTION_THIRD: 0.248,
                     MOTION_FIFTH: 0.188, MOTION_TRITONE: 0.079},
    MOTION_STEP:    {MOTION_SAME: 0.126, MOTION_STEP: 0.474, MOTION_THIRD: 0.214,
                     MOTION_FIFTH: 0.149, MOTION_TRITONE: 0.036},
    MOTION_THIRD:   {MOTION_SAME: 0.141, MOTION_STEP: 0.343, MOTION_THIRD: 0.289,
                     MOTION_FIFTH: 0.184, MOTION_TRITONE: 0.043},
    MOTION_FIFTH:   {MOTION_SAME: 0.154, MOTION_STEP: 0.329, MOTION_THIRD: 0.233,
                     MOTION_FIFTH: 0.239, MOTION_TRITONE: 0.045},
    MOTION_TRITONE: {MOTION_SAME: 0.140, MOTION_STEP: 0.350, MOTION_THIRD: 0.210,
                     MOTION_FIFTH: 0.090, MOTION_TRITONE: 0.210},
}

# P(the second move REVERSES direction | two same-class moves in a row), WTC preludes.
#
# This is what stops a correct marginal from still sounding wrong. Bach's step motion is a
# NEIGHBOUR, not a walk: 0.569 of step->step reverses (+1,-1 / +2,-2 / -2,+2 / -1,+1 are the four
# commonest non-static bigrams in the corpus). The same is true of the fifth at 0.557, and THAT is
# the mechanism behind his mean circle run of 1.39 bars -- he does not stop the chain, he turns it
# round. A generator emitting monotonic step chains would hit ROOT_MOTION_TARGET exactly and still
# sound like a sequence.
MOTION_REVERSAL_P: dict[str, float] = {
    MOTION_STEP:  0.569,
    MOTION_THIRD: 0.500,   # 3rds reverse at chance; no directional preference measured
    MOTION_FIFTH: 0.557,
}

# --- The circle-of-fifths CHAIN, as a DEVICE (campaign row A5) ---------------------------------
#
# The predicate is `folded == +5` EXACTLY, never `abs(folded) in {5, 6}`: 17.8% of runs under the
# looser reading are alternating TRITONE oscillations rather than fifths chains, which is a
# measurement artefact the campaign's own section 1.1 inherited.
#
# What the corpus says a chain IS: rare, short, mid-phrase, and functionally shaped.
#   * 60.6% of 439 measured movements contain NO chain of length >= 2 at all; 86.8% contain none
#     of length >= 3. In the WTC preludes 35 of 49 contain none.
#   * Where one occurs it is 2 or 3 barlines long in 89.7% of cases; median span 3 bars.
#   * It is ENTERED from a step (0.355) or a third (0.305) and LEFT to a step (0.365) or a third
#     (0.273) -- essentially never from or to another same-direction fifth.
#   * It DEPARTS a dominant (2.17x baseline), LANDS on a predominant (1.94x), and is FOLLOWED by
#     a dominant (1.76x). It does NOT land on the tonic (0.72x).
#   * It sits mid-piece (median position 0.45 through the movement), not at a close.
#
# The cadence-adjacency figure the first reading reported was withdrawn on confirmation: on the
# WTC 49 it rests on 4-5 events and is indistinguishable from baseline. What survives, and is what
# the engine uses, is the functional shape and the rarity.
CIRCLE_STEP_SEMITONES: int = 5          # folded +5 = up a fourth = descending fifths
CIRCLE_RUNS_PER_100_BARS: float = 1.27  # pooled over 439 movements / 26,693 bars
CIRCLE_RUN_LENGTHS: tuple[int, ...] = (2, 3)   # 89.7% of chains that occur at all

# The Step 3 acceptance ceiling on mean chain length outside a DECLARED circle device.
#
# Campaign section 1.1 says Bach's "longest run anywhere" is 5. Row A6 measured that and it is
# true of the WTC-49 only: over 651 movements the corpus reaches 12 (prelude BWV 534/1) and 21
# (toccata BWV 540/1). The defensible statement is the DISTRIBUTION -- 96.2% of movements top out
# at 5 or less, per-piece mean chain is 1.33 at the median, and NO movement in 651 has a mean
# above 4.17. So the check is written against the corpus's own p90 with the corpus maximum as a
# hard ceiling, not against a single WTC number. Our `prelude_fortspinnung` measures 10.71, which
# is outside the entire corpus -- a stronger indictment than the original framing.
CIRCLE_MEAN_RUN_TARGET: float = 2.0
CIRCLE_MEAN_RUN_CEILING: float = 4.2
