"""The MEASURED bar-to-bar root-motion grammar of Bach's figuration writing.

Every number here is a statistic over `tHarmony` roots read at the downbeat, for the harmonic
grammar campaign (docs/Tier3_Design/harmonic_grammar_campaign.md, rows A3/A5/A6). They carry
NORMATIVE force -- they are the target the figuration path's harmony is authored against -- so
they live here rather than module-private (L002).

They are a CORPUS FACT informing an AUTHORED design, never a learned model: the sampler in
`planner.harmonic_grammar` is an explicit hand-written grammar whose distributions happen to be
measured rather than invented. The corpus-learning postmortem forbids the other thing.

**WHICH CORPUS GENERATION EACH ROW WAS MEASURED ON -- the stamp is PER ROW, not per file.** The
chord identifier landed 2026-08-04 and rebuilt the column entire (688k vertical-slice rows to
162k beat-aligned ones, `interpret/3.0.0`), so a number taken before it is measured on a retired
substrate. A single file-wide date hid that, and hiding it is what this split exists to stop.

  * `ROOT_MOTION_TARGET`, `ROOT_MOTION_TRANSITION`, `MOTION_REVERSAL_P` -- **the RETIRED
    2026-08-02 salami column, and STILL NOT REPLACED -- but as of 2026-08-05 that is a RULING
    rather than a gap.** Section 5.21 re-measured all three, twice, agreeing bit-for-bit; section
    5.23 ran the adversarial pass they were waiting on and **REFUSED the row as proposed**. Seven
    independent implementations reproduce all thirteen figures bit-for-bit on 100.0000% bar
    calibrations, which settles only that they share one definition.

    What the adversary found, in the order it bites:
      - the transition table carries NO sequential information for three of four classes against a
        composition-preserving null (fifth lift 1.07 p=0.180, same 1.23 p=0.090, step 1.18 p=0.015
        dead after correction; only `third` clears, at 1.47 p=0.0004), and out of sample the
        previous class does not beat the marginal at all (+0.024 bits, CI [-0.063, +0.011]). So
        `ROOT_MOTION_TRANSITION` should be `ROOT_MOTION_TARGET` plus ONE third-stickiness term of
        about +0.10, not twenty-five free cells;
      - the CURRENT ROOT's scale degree is the better conditioner (+0.076 bits, CI excluding zero;
        MI 0.158 bits against prev-class's 0.054), and the process is not first-order anyway;
      - the reversals measure the DIATONIC SCALE, not Bach. The step availability baseline is
        exactly 0.5 in every diatonic scale, and 22 of the 144 fifth-repeats are FORCED to reverse
        at degrees 4 and 7 -- an availability baseline of 0.5694 against the observed 0.5764, a
        lift of 1.012. The SHIPPED `[step] = 0.569` is refuted with them (corpus 0.4658
        [0.4404, 0.4929], on the wrong side of chance), as is `[fifth] = 0.557` (corpus 0.5052
        [0.4803, 0.5299]); `[third] = 0.500` and its comment are CONFIRMED and stay.

    `ROOT_MOTION_TARGET` is the one row to adopt, and NOT at section 5.21's values: the direction
    is unanimous -- every value below sits outside all eight population intervals -- but the
    magnitude is ~.185/.285/.205/.289/.036, not .176/.273/.195/.326/.030. It is not written yet
    because three caveats must be built WITH it rather than after it: every class is overdispersed
    per piece (a population mean, not a per-piece target), the tritone is zero-inflated AND
    undeliverable by the renormalising sampler (.030 realises as .0070, since a tritone root move
    is reachable from only 23.4% of diatonic states), and `same` is a harmonic-rhythm statistic
    rather than a root motion (chord-to-chord sampling gives 0.000 on all eight populations).

    **The one measurement that would end the row** is the DEGREE-conditioned emission table tested
    against a composition-preserving null at corpus power. If it survives, this table is DELETED
    rather than re-tuned; if it does not, the mechanism collapses to the marginal plus one term.
  * The `CIRCLE_` block below -- **the 2026-08-04 beat-aligned column**, re-measured 2026-08-05
    (section 5.22) by three implementations sharing no code path, agreeing on all 1,221
    movements, bar tables calibrated at 100.0000% against `vNoteStrict.bar`, and an adversarial
    pass of five attacks that failed to overturn any of it.

**Slice.** WTC preludes (BWV 846-893, ordinal 1; 49 movements), bar root = the `tHarmony` row
COVERING the bar's start instant; a bar whose start falls in a withheld gap has no downbeat root
and its moves are dropped, never bridged. The wider prelude slice agrees closely, and row A6
established that the grammar is genre-INVARIANT at this level -- re-run on the clean column
(section 5.22: 14 slices, 614 movements, 35,789 moves) it still holds, at **65 containments out
of 65**, with between-slice sd 0.22-0.37 of within-slice per-piece sd on every class.
**One grammar, not per-slice grammars.**

**Direction convention.** Motion is `(next_root_pc - root_pc) mod 12` folded into [-5, +6]. So
`+5` is up a fourth, which IS the descending-fifths direction, and `-5` is down a fifth. The
tritone always folds to `+6`.
"""

from fractions import Fraction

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
#
# RETIRED COLUMN, KNOWN STALE (see the module docstring). Re-measured twice on the clean column
# at .176/.273/.195/.326/.030 (section 5.21); held pending the adversarial pass. Read by no code.
ROOT_MOTION_TARGET: dict[str, float] = {
    MOTION_SAME:    0.147,
    MOTION_STEP:    0.381,
    MOTION_THIRD:   0.241,
    MOTION_FIFTH:   0.178,
    MOTION_TRITONE: 0.053,
}

# P(next class | current class), away from cadences (WTC preludes, 1,841 bigrams).
#
# RETIRED COLUMN, KNOWN STALE (see the module docstring). On the clean column the load-bearing
# row REVERSES -- P(fifth|fifth) 0.422 against P(step|step) 0.382 (section 5.21) -- so the
# sentence below is false of the corpus in front of us and true only of the substrate it was
# mined from. Held, not rewritten, because the adversarial pass has not run and this table, the
# marginal above and the reversals below move together or not at all.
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
# RETIRED COLUMN, KNOWN STALE (see the module docstring). Clean column: step 0.529, fifth 0.576,
# third 0.358 -- and the third's bootstrap interval [0.230, 0.509] contains the 0.500 below, so
# even re-measured it is not ready to ship (section 5.21).
#
# This is what stops a correct marginal from still sounding wrong. Bach's step motion is a
# NEIGHBOUR, not a walk: 0.569 of step->step reverses (+1,-1 / +2,-2 / -2,+2 / -1,+1 are the four
# commonest non-static bigrams in the corpus). The same is true of the fifth at 0.557, and THAT is
# the mechanism behind his mean circle run of 1.39 barlines -- 1.22 on the beat-aligned column
# (section 5.22), which does not disturb the mechanism -- he does not stop the chain, he turns it
# round. A generator emitting monotonic step chains would hit ROOT_MOTION_TARGET exactly and still
# sound like a sequence.
MOTION_REVERSAL_P: dict[str, float] = {
    MOTION_STEP:  0.569,
    MOTION_THIRD: 0.500,   # 3rds reverse at chance; no directional preference measured
    MOTION_FIFTH: 0.557,
}

# --- The circle-of-fifths CHAIN, as a DEVICE (campaign row A5) ---------------------------------
#
# Re-measured 2026-08-05 on the beat-aligned column (section 5.22). A CHAIN is a maximal run of
# consecutive `folded == +5` moves, counted in BARLINES, of length >= 2 -- so a chain of 2 spans
# 3 bars.
#
# The predicate is `folded == +5` EXACTLY, never `abs(folded) in {5, 6}`. That guard matters MORE
# on this column, not less: 54.3% of runs under the looser reading are not pure fifths chains,
# against 17.8% on the retired column, and the loose reading is where section 1.1's inherited
# "longest run is 12" came from. The strict maximum anywhere in the corpus is 6.
#
# What the corpus says a chain IS: rare, short, mid-piece, and functionally shaped.
#   * 60.9% of 1,221 movements contain NO chain at all; 83.5% contain none of length >= 3. In the
#     WTC preludes 32 of 49 contain none.
#   * Where one occurs it is 2 or 3 barlines long in 84.3% of cases; median span 3 bars; mean
#     2.52 barlines, cluster-bootstrap 95% [2.458, 2.588].
#   * 99.4% of movements top out at 5 barlines or less. The corpus maximum is 6.
#   * It is ENTERED from a step (0.285), a repeated root (0.249) or a third (0.235), and LEFT to a
#     step (0.333), a third (0.218) or a repeated root (0.204). It is entered from or left to
#     another fifth at 0.179 / 0.168 -- which can only be a `-5`, a direction REVERSAL, since a
#     neighbouring `+5` would extend the chain. That is section 5.21's oscillation mechanism seen
#     from the other end, not an anomaly.
#   * It DEPARTS a dominant (2.11x baseline) and LANDS on a predominant (1.72x). It does NOT land
#     on the tonic (0.67x).
#   * It sits mid-piece (median position 0.506 through the movement), not at a close.
#
# Two claims the earlier reading carried are STRUCK rather than restated. The cadence-adjacency
# figure was withdrawn on confirmation (on the WTC-49 it rests on 4-5 events). And "FOLLOWED by a
# dominant (1.76x)" does not survive: 1.27x corpus-wide, and 0.83x on the prelude slice and 0.65x
# on the WTC-49 -- BELOW baseline on both populations this device is authored for, where the
# commonest follower is the tonic.
CIRCLE_STEP_SEMITONES: int = 5          # folded +5 = up a fourth = descending fifths
CIRCLE_RUNS_PER_100_BARS: float = 1.405  # 1,209 chains / 86,065 bars, 95% [1.284, 1.528]
CIRCLE_RUN_LENGTHS: tuple[int, ...] = (2, 3)   # 84.3% of chains that occur at all

# The Step 3 acceptance ceiling on mean chain length outside a DECLARED circle device, over ALL
# maximal `+5` runs of a movement (singletons included), in barlines.
#
# Section 1.1 says Bach's "longest run anywhere" is 5. Row A6 corrected that to "true of the
# WTC-49 only; the corpus reaches 12 (prelude BWV 534/1) and 21 (toccata BWV 540/1)" -- and THAT
# correction was the retired column's noise. Re-measured strictly, BWV 534/1 tops out at 4 and
# BWV 540/1 at 1, so section 1.1's original claim was very nearly right.
#
# The check is written against the corpus's own p90 with the corpus maximum as a hard ceiling,
# never against a single movement. The distribution is stated with the ceiling because a maximum
# over movements is a fragile statistic: median 1.00, p90 1.571, p95 1.857, p99 2.400, max 3.000
# -- and that maximum is three movements tying exactly (BWV 527/1, 558/1, 581/1), so leaving any
# one out does not move it.
#
# NO like-for-like ENGINE number exists to compare against yet. The 10.71 this block used to cite
# for `prelude_fortspinnung` comes from section 1.1's table, which counts `5 or 6 semitones` --
# the LOOSE predicate -- while this ceiling is strict `+5`. Section 5.11's strict engine read
# (mean 2.00-2.50, max 4) is `prelude_figural` after the sampler was rebuilt, a different genre
# and a different engine state. Whoever next sweeps fortspinnung should take the strict number.
CIRCLE_MEAN_RUN_TARGET: float = 1.571   # the corpus's own p90 over 1,052 movements with a run
CIRCLE_MEAN_RUN_CEILING: float = 3.0    # the corpus maximum; p99 is 2.400

# --- Chord QUALITY vetoes (S18 Q2, #0290) -------------------------------------------
# Measured on the beat-aligned `interpret/3.0.0` column over the prelude SLICE. These are
# POLICY read off a measurement: the mined artefact records what is THERE, and these
# decide what may be EMITTED. Keeping the two apart is deliberate -- a table quietly
# pruned to what we are willing to play is no longer a measurement of anything.

# A `dominant`-function chord takes NO minor-flavoured quality. Not "rarely": exactly
# .000 for all three over 2,490 dominant chords (measurements S8.3) -- three exact zeros
# in a table where nothing else is zero. So it is a VETO applied before the draw and never
# a small weight inside it: a rule the corpus states this cleanly should be UNABLE to
# fire, not merely unlikely to.
DOMINANT_VETOED_QUALITIES: frozenset[str] = frozenset({"minor7", "minor", "major7"})

# `dim7` is ATTESTED BUT NOT USABLE: 3 chords in 162,461 corpus-wide, X2/df 0.95, sd .001
# -- the one quality consistent with a single shared rate, because that rate is zero. It
# stays in the artefact at its measured value (dropping the column would make a reader
# guess which of eight is missing) and is vetoed HERE instead, so a 0.00002 probability
# cannot sit in a table where someone later reads it as a live option.
UNEMITTABLE_QUALITIES: frozenset[str] = frozenset({"dim7"})

# The longest CHORD SPAN (whole-note units) that may NOT draw a seventh -- a chord AT or under it
# draws a plain triad. A seventh is a "the chord has time to unfold" event: a two-voice surface
# needs a free onset beyond the triad to sound the fourth distinct tone, and a SINGLE per-bar chord
# has none however the bar is metred, so it draws a plain triad instead (quality_draw.draw_quality;
# its Q3 mirror in quality_invariants exempts the triad repeat this forces). The gate is on the
# chord's length in the NOTE STREAM, never a bar count -- the same notes rebarred are the same notes,
# so rebarring must not change the quality drawn (operator ruling 2026-08-24). The threshold is a
# dotted half (3/4): a half note (a single 2/4 bar) had always drawn a triad, but a single 3/4 or
# 6/8 bar (0.75) slipped past the earlier 1/2 threshold and drew a seventh the sparse per-bar
# figuration could not sound -- chord_not_stated on every 3/4 prelude (operator ruling 2026-08-24:
# a single per-bar chord draws a triad regardless of metre). Only a DWELLING chord (a 7th chord's
# proper home; finding #0328) spans past this and may draw the seventh, which the accompaniment's
# extra onsets then voice. The durable form is a free-accompaniment-onset gate (finding #0328 owns
# it, at the realization layer where the onset count lives); this span threshold is the
# draw-layer-available proxy. Deliberately metre-free in mechanism, tuned by ear at the audition.
MIN_SEVENTH_SPAN: Fraction = Fraction(3, 4)
