# Subject and Counter-Subject Designer's Guide

## Status

**Superseded; kept as a historical record (bannered 2026-12-07).** This guide was the design
basis of the retired kopfmotiv/CP-SAT subject generator (deleted @`128812bf`, 2026-08-19;
`subject_generator_retirement.md`), and its rule list is `pair_rules.md`, superseded with it.
The live authority for subjects and countersubjects is
`docs/Tier3_Design/counterpoint_solver_legal_set.md` (legality = the subject-hard set;
preference is the objective); subjects are composed, then frozen
(`sg_engaging_subjects_solution.md`, `subject_quality_first.md`), and the committed library is
described in `data/counterpoint/subjects/_readme.md`. The music theory below (Taneyev's Jv
index, suspension compatibility, the failure modes of §13) remains a sound reference; the
implementation names it cites (the cell catalogue, `CellTables`, `score_pair_sequenceability`,
`count_clean_stretto_offsets`) belong to the retired generator. Episodes are planned as
transposed repetitions of a paired skeleton (`src/episode/_readme.md`,
`viterbi_design.md`).

As first written: Normative. Last updated: 2026-06-10.

Scope note (operator ruling 2026-06-10): section 12's cell
compatibility tables are **superseded for episode generation** —
episodes are built by Kopfmotiv skeleton sequencing
(docs/Tier3_Design/viterbi_design.md, implemented in `src/episode/`).
Sections 1-11, 13-14 remain normative for subject/CS design. The cell
tables still computed in subject stats output are diagnostics, not
episode inputs; their long-term status is an open ruling.

---

## 1. The Pair as the Unit

A subject alone is half a design. The subject and counter-subject (CS) are
co-designed as a single unit called the **pair**. Every quality metric,
every constraint, every design decision applies to the pair, not to
either voice in isolation.

The pair must satisfy all of the following simultaneously:

- Each voice is a good melody on its own (§3, §4)
- The two voices together form correct invertible counterpoint (§6)
- The pair works at all required stretto offsets (§10)
- The pair yields usable fragments for episodes (§9)
- The pair is cleanly transposable at multiple diatonic levels (§11)

A subject that scores well on solo metrics but produces a weak CS is a
bad subject. The generator must evaluate pairs, not subjects.

---

## 2. Subject Structure (summary)

Detailed in subject_architecture.md. Repeated here for cross-reference.

The subject has three zones:

- **Kopfmotiv**: the opening gesture. Establishes the key, presents the
  head motif. Rhythmically distinctive — the listener must recognise it
  on every recurrence.
- **Fortspinnung**: the continuation. Develops momentum, moves through
  the harmonic space. Running or sequential character.
- **Kadenz**: the cadential approach. Broadens rhythmically, converges
  on the cadence formula. Lands on a structurally significant degree.

The subject's harmonic trajectory typically moves from tonic toward
dominant (or vice versa in a dominant-opening subject).

---

## 3. Counter-Subject Structure

The CS has its own three-zone structure, aligned with the subject's zones:

- **CS kopfmotiv**: a recognisable opening gesture. Must be distinctive
  enough that the listener thinks "there's the counter-subject" every
  time it enters. This is the CS's brand. It is derived from the
  subject's material by transformation (§5), not invented independently.
- **CS fortspinnung**: aligned with the subject's fortspinnung. Provides
  complementary motion — when the subject moves, the CS sustains or
  moves contrarily. Derived from subject material with increasing
  freedom (motivic liquidation: see §3.1).
- **CS kadenz**: aligned with the subject's kadenz. Broadens toward a
  cadentially appropriate degree. May use conventional cadential
  formulae rather than subject-derived material.

### 3.1 Motivic Liquidation

The degree of closeness to the subject's material decreases through the
zones. The CS kopfmotiv is the most motivically strict (closest
transformation of the subject's head). The CS fortspinnung is freer —
same rhythm but adjusted pitches, or same intervals with altered rhythm.
The CS kadenz may abandon the subject's motifs entirely in favour of a
conventional cadential formula. This graduated loosening is standard
baroque practice and is called motivic liquidation (Schoenberg's term).

### 3.2 Harmonic Goal

The CS has its own harmonic trajectory, complementary to the subject's.
If the subject moves from tonic to dominant, the CS should outline a
path that fills out the harmony — perhaps starting on a chord tone of
the dominant and moving toward the tonic, or arpeggiating through
intermediate harmonies the subject doesn't touch. The two trajectories
together should outline a complete harmonic progression. A CS with no
harmonic direction is a sequence of consonant pitches, not a melody.

---

## 4. Multi-Viewpoint Quality Assessment

Every candidate pair must pass independent assessment from each of the
following viewpoints. This structure is adapted from Ebcioğlu's CHORAL
system (270+ rules in 5 viewpoints for chorale harmonisation), reframed
for two-voice fugal counterpoint.

### 4.1 Solo Melodic Quality (applied to each voice independently)

Each voice, heard alone, must be a viable melody:

- **Step preference**: steps are more common than leaps. A melody that
  is all leaps sounds jagged; one that is all steps sounds like a scale.
  The ratio should favour steps without excluding leaps.
- **Leap recovery**: a leap should be followed by stepwise motion in the
  opposite direction. Two consecutive leaps in the same direction are
  permitted but rare; three are a fault.
- **Range**: each voice stays within a singable range. No note should
  stray outside the instrument's register for that voice.
- **Climax**: each voice should have a single highest (or lowest) point
  per phrase — a melodic peak that gives the line shape. A melody that
  wanders aimlessly in a narrow band fails this test.
- **Repeated notes**: consecutive repeated pitches are rare in baroque
  melody. More than two in succession is a fault except at the opening
  (pedal-point effect).
- **Forbidden intervals**: augmented seconds and tritone leaps are
  forbidden in melody (they are harmonic intervals, not melodic ones).
- **Rhythmic variety**: a melody with all identical note values is
  monotonous. At least two distinct durations should appear; three or
  more is preferred.

### 4.2 Voice-Pair Consonance (applied to each pair of voices)

At every point where both voices sound simultaneously:

- **Strong-beat consonance**: at strong beats, the interval between the
  voices must be consonant (unison, third, fifth, sixth, octave). A
  dissonance on a strong beat is permitted only as a properly prepared
  suspension (§8).
- **Weak-beat tolerance**: on weak beats, dissonances are tolerated if
  they are approached by step and left by step (passing tones, neighbour
  tones). A dissonance that is leapt to or leapt from is a fault (R015).
- **Parallel fifths and octaves**: forbidden in similar motion between
  any consecutive pair of strong beats. This is a hard constraint with
  no relaxation.
- **Hidden fifths and octaves**: motion in the same direction arriving
  at a perfect interval, where the upper voice moves by leap. Less
  severe than open parallels (R014) but still penalised.
- **Voice crossing**: the CS should not cross below the subject (or
  above, when inverted). Brief crossing for a single beat is tolerable;
  sustained crossing destroys the identity of the voices.
- **Minimum separation**: the voices must maintain enough registral
  distance for auditory streaming — the listener must hear two
  independent lines, not one blurred texture. A sustained separation of
  less than a fourth risks perceptual fusion (Bregman).

### 4.3 Voice-Leading and Dissonance Treatment

Beyond simple consonance checking, the structural voice-leading must
be correct:

- **Passing tones**: approached by step, left by step, in the same
  direction. Always on weak beats.
- **Neighbour tones**: approached by step, left by step back to the
  original note. Always on weak beats.
- **Suspensions**: prepared on a weak beat (consonant), held into a
  strong beat (now dissonant), resolved down by step on the next weak
  beat. See §8 for which suspensions are compatible with invertibility.
- **No unprepared strong-beat dissonance** except appoggiaturas, which
  are rare in strict counterpoint and not used in this system.

### 4.4 Global Pair Quality

The pair as a whole is assessed for:

- **Invertibility**: the pair must work with voices swapped (§6).
- **Stretto compatibility**: the pair must work when overlapped at
  required offsets (§10).
- **Sequenceability**: the pair must be cleanly transposable at 3+
  diatonic levels without parallel faults (§11).
- **Episode fragment yield**: the pair must produce a rich catalogue of
  usable fragments for episodes (§9).
- **Harmonic completeness**: the two harmonic trajectories together
  outline a full progression, not just parallel chord-tone motion.

---

## 5. The Transformation Catalogue

The CS is derived from the subject by transformation. It is not invented
independently. The following transformations are available:

### 5.1 Core Transformations

| Transform | Pitch effect | Rhythm effect |
|---|---|---|
| Inversion | intervals reversed in direction | unchanged |
| Augmentation | unchanged | durations multiplied (×2, ×3/2) |
| Diminution | unchanged | durations divided (÷2) |
| Retrograde | time order reversed | time order reversed |
| Retrograde-inversion | direction + time reversed | time order reversed |

### 5.2 Compound Transformations

Transformations compose. The most useful compounds for CS design:

- **Inverted augmentation**: contrary motion at half speed. The safest
  CS derivation — contrary motion prevents parallel pitch, augmentation
  prevents parallel rhythm.
- **Retrograde augmentation**: reversed time at half speed. Metric
  accent risk is reduced by the stretch.
- **Inverted diminution**: contrary motion at double speed. Produces a
  faster CS, appropriate only when the subject is unusually slow.

### 5.3 Safety Ranking of CS Derivation Strategies

Ranked from safest to most dangerous:

1. **Inversion + augmentation** — contrary motion guaranteed, rhythmic
   independence from augmentation. Preferred default.
2. **Inversion + rhythmic redistribution** — contrary motion guaranteed,
   independence from redistribution. Must pass complementarity gate.
3. **Inversion + same rhythm** — contrary motion in pitch, no rhythmic
   independence. First-species texture. Stiff but correct.
4. **Retrograde + augmentation** — time-reversed at half speed. Metric
   accent risk exists: check that long notes don't land on weak beats.
5. **Augmentation only (same pitch direction)** — parallel motion in
   pitch, independence only from slower speed. Needs heavy parallel-
   interval penalisation.
6. **Transposition + same rhythm** — FORBIDDEN. Pure parallel motion.

### 5.4 Retrograde and Metric Accent

Retrograde reverses the time order of durations. A figure whose long
note falls on beat 1 will, in retrograde, have its long note at the
end — possibly landing on a weak beat. Retrograde is valid but cells
whose retrograde puts a notably long duration on a weak beat should be
penalised. Cells with uniform or near-uniform rhythm are safest for
retrograde.

---

## 6. Invertible Counterpoint

### 6.1 The Requirement

When the answer enters, the voices swap: the subject moves to the lower
voice and the CS moves above. The CS must work both above and below the
subject. This is invertible counterpoint, and it is not optional — it
is structural. If the CS only works in one position, half the entries
in the piece are broken.

### 6.2 Taneyev's Jv Index

Sergei Taneyev's Convertible Counterpoint in the Strict Style (1909)
provides the mathematical framework for computing which intervals are
safe under any vertical shift. His system is directly implementable.

The **vertical shift index Jv** is the net diatonic transposition
distance. Taneyev numbers intervals from 0 (unison), not 1:

    unison=0, second=1, third=2, fourth=3, fifth=4, sixth=5, seventh=6, octave=7

When voice II shifts down by an octave: Jv = −7.
When voice II shifts down by a twelfth: Jv = −11.
When voice II shifts down by a tenth: Jv = −9.

The derivative interval is: n = m + Jv, where m is the original
interval and n is the interval after the shift.

### 6.3 Interval Tables

For each Jv, every interval maps to a derivative interval:

**Jv = −7 (invertible counterpoint at the octave):**

| Original (m) | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|---|
| Derivative (m + Jv) | −7 | −6 | −5 | −4 | −3 | −2 | −1 |
| Names | uni→oct | 2nd→7th | 3rd→6th | 4th→5th | 5th→4th | 6th→3rd | 7th→2nd |

The critical entry: a **fifth (4) becomes a fourth (−3)**. In two-part
writing, a fourth above the bass is dissonant. Therefore, at Jv = −7,
fifths between the voices are forbidden.

**Safe intervals at Jv = −7**: unison/octave, third, sixth.
**Forbidden**: fifth (becomes fourth), and by extension, any interval
that maps to a dissonance in the derivative.

### 6.4 Compound Indices

When the pair must work at multiple shift distances simultaneously
(e.g., at the octave AND at the tenth), the allowed intervals are
the intersection of the interval tables for all required Jv values.
The existing `combined_safe_intervals` (now `theory/harmony_intervals.py`) computes
exactly this. Taneyev's algebra formalises what we already do.

### 6.5 Variable Intervals

Some intervals are consonant in the original but dissonant in the
derivative (or vice versa). Taneyev marks these with an "X" and
requires they be treated as dissonant in both positions — approached
and left by step, never on a strong beat except as a properly prepared
suspension. The CS generator must identify variable intervals for each
required Jv and constrain them accordingly.

### 6.6 Suspension Compatibility Under Inversion

Not all suspension types survive inversion. At Jv = −7:

- **7-6 suspension** inverts to **0-1** (unison to second): valid.
  The resolution is still downward by step.
- **2-3 suspension** inverts to **−5 to −4** (sixth to fifth): valid
  in practice (the "resolution" moves to a consonance).
- **4-3 suspension** inverts to **−3 to −4** (fourth to fifth): the
  "resolution" moves to a MORE dissonant interval. FORBIDDEN at Jv=−7.
- **9-8 suspension** inverts to **−6 to −7** (seventh to octave): the
  resolution is valid but the preparation interval (ninth=second) is
  dissonant. Requires special handling.

**Rule**: at Jv = −7, use only 7-6 and 2-3 suspensions. They invert
to each other. Avoid 4-3 suspensions entirely. This is the key
constraint on suspension chains (§8) when invertibility is required.

---

## 7. Rhythmic Relationship

### 7.1 Complementarity

Rhythmic independence is what makes the listener hear two voices rather
than one thickened line. The primary measure of independence is: **do
the attacks coincide?** If both voices attack simultaneously at most
beats, they are rhythmically locked — parallel rhythm regardless of
pitch direction.

The complementarity score (already implemented in
`score_rhythmic_complementarity`) measures the fraction of CS onsets
that fall between subject onsets. Higher is better. A score below 0.3
indicates dangerous rhythmic lock-step.

### 7.2 Offset/Stagger as a Structural Device

Bach's technique: take the subject (or a fragment), offset it by a beat
or two. The CS enters the subject's own material at a delay. This
creates rhythmic complementarity automatically — when one voice is in
its active passage, the other is sustaining or in a different part of
the figure. The stagger is the primary mechanism that prevents rhythmic
coincidence.

Useful stagger values: 1 beat, 2 beats, half a bar. Larger staggers
risk losing the canonic relationship.

### 7.3 Parallel Rhythm as a Design Fault

Two voices with identical rhythm produce note-against-note texture
regardless of pitch relationship. Even with contrary pitch motion,
simultaneous attacks at every beat create a stiff, mechanical sound
(first-species counterpoint). This is acceptable as an occasional
texture (e.g., cadential bars) but must not be the prevailing
character of the CS. If the CS rhythm is derived from the subject's
rhythm, the derivation must alter the rhythm — augmentation, redistri-
bution, or stagger. Identity (same rhythm, no stagger) is a last resort.

### 7.4 Metric Accent Preservation

A transformation that disrupts metric accent sounds wrong even if it's
harmonically correct. Specifically:

- Augmentation is metrically safe: all accents are preserved (just
  stretched).
- Diminution may disrupt accents if the halved durations misalign with
  strong beats.
- Retrograde disrupts accents unless the original rhythm is uniform.
- Inversion does not affect rhythm at all.

Check: after transformation, do the long notes still fall on strong
beats? If not, penalise or reject.

---

## 8. Suspension Chains

### 8.1 Suspensions as a Constructive Principle

A suspension chain is not a tolerated dissonance — it is an engine that
drives the CS forward. Each link in the chain is a tension-resolution
cycle (Principle 1). The pattern:

1. **Preparation** (weak beat): a consonant note is held.
2. **Dissonance** (strong beat): the held note becomes dissonant against
   the moving voice.
3. **Resolution** (next weak beat): the suspended note resolves down by
   step to a consonance.

A chain connects multiple cycles: the resolution of one suspension
becomes the preparation for the next. This produces a naturally
descending line with inherent rhythmic syncopation — the CS attacks
are shifted relative to the subject's strong beats.

### 8.2 Invertible Suspension Types

At Jv = −7 (the standard invertibility requirement):

- **7-6 chain**: the suspended voice holds a seventh, resolves to a
  sixth. Inverts to 0-1 (unison to second). Both original and
  derivative are valid. This is the primary suspension chain for
  invertible counterpoint.
- **2-3 chain**: the suspended voice holds a second, resolves to a
  third. Inverts to 5-4 (sixth to fifth). Valid in both positions.
  This is the inverse of the 7-6 chain.
- **4-3 chain**: FORBIDDEN at Jv = −7. The fourth inverts to a fifth,
  and the "resolution" to a third inverts to a sixth-to-fifth
  progression that sounds like a suspension resolving upward.

### 8.3 Suspension Chains and CS Character

A 7-6 suspension chain produces:
- A naturally descending melodic line (each resolution steps down).
- Syncopated rhythm (attacks on weak beats, held into strong beats).
- Built-in tension and release at every strong beat.
- A "slower" character than the subject — the tied notes span two beats.

This makes suspension chains a natural CS strategy: they are slow,
directional, tension-rich, and invertible. They also solve the "sounds
nice solo" problem — a descending chain of suspensions is a standard
baroque melodic pattern with inherent shape.

### 8.4 When to Use Suspensions

Suspensions are most effective in the CS fortspinnung zone, where
directed motion is needed. The CS kopfmotiv should establish the CS's
identity with a distinctive melodic gesture (not a suspension). The CS
kadenz may use a suspension resolving into the cadence formula.

Suspensions are not appropriate everywhere. A CS that is all suspensions
is as monotonous as one that is all steps. The suspension chain is one
strategy among several; it should appear in some CS candidates but not
all (Principle 8: emphasis requires contrast).

---

## 9. Fragmentation

### 9.1 The Cell as the Primitive

A **cell** is a contiguous sub-sequence of 2 or more notes extracted
from the subject, CS, answer, or any transformation thereof. Cells are
the building blocks of both the CS and of later episodes.

### 9.2 Extraction

From each source (subject, CS, answer), extract every contiguous
sub-sequence of 2+ notes. For each, also generate:

- **Inversion**: intervals reversed in direction.
- **Augmentation**: durations doubled (reject if any duration falls
  below the minimum playable duration).
- **Diminution**: durations halved (reject if any falls below minimum).
- **Retrograde**: time order reversed.
- **Retrograde-inversion**: both reversed.

Deduplicate by (degree pattern, duration pattern). The result is the
**cell catalogue**.

### 9.3 Chains

Cells that are shorter than one bar can be concatenated into **chains**
that fill a bar or a zone. Chain quality is scored by:

- **Boundary smoothness**: the last degree of one cell and the first
  degree of the next should be connected by step or small leap.
- **No stall**: a cell with a long closing note (cadential gesture)
  should not appear mid-chain — it sounds like the music stopped and
  restarted.
- **Source diversity**: chains that combine cells from different sources
  (e.g., subject head + CS tail) are more interesting than chains
  repeating the same cell.

### 9.4 Consonance Checking of Cells

Each cell (or chain) is tested against the subject material it will
accompany, at a given time offset and voice separation:

- Strong-beat consonance (hard constraint).
- No parallel fifths or octaves (hard constraint).
- No cross-relations (hard constraint).
- Weak-beat dissonances approached and left by step (tolerance).

### 9.5 Pitch Adjustment

Cells are flexible shapes, not rigid templates. When a cell is mostly
consonant but has 1-2 pitches that clash at the alignment point, those
pitches may be adjusted by a single diatonic step to restore consonance.

Constraints on adjustment:

- **Maximum displacement**: 1 diatonic step per note.
- **Contour preservation**: the sign of each interval must not change.
  If the cell goes up-down-up, the adjusted cell must go up-down-up.
- **Adjustment threshold**: if more than one-third of the notes need
  nudging, the cell doesn't fit at this alignment — reject it rather
  than distorting it beyond recognition.

The CP-SAT solver's role in CS assembly: given a candidate cell with
N pitches, fix the consonant ones, mark the dissonant ones as variables
(domain: original degree ± 1), add contour-preservation constraints,
and solve. This is a tiny problem — fast and close to the original.

### 9.6 CS Assembly from Cells

The CS is assembled by selecting one validated cell or chain per zone:

1. For each subject zone (kopfmotiv, fortspinnung, kadenz), enumerate
   candidate cells from the catalogue that span the zone's duration.
2. Check each candidate against the subject at that zone's alignment.
3. Apply pitch adjustment where needed (§9.5).
4. Select one cell per zone, subject to:
   - Step connection at zone boundaries (the last degree of one zone
     and the first degree of the next differ by at most a step).
   - Global quality metrics (§4.4).
5. The full CS is the concatenation of the three zone cells.

### 9.7 The Shared Catalogue

The cell catalogue is built once per subject and stored on the
GeneratedSubjectPair. When episodes are built later, they draw from
the same catalogue. No re-extraction is needed. The CS generation and
episode generation share a common library of pre-validated building
blocks.

This has a design consequence: a CS that is assembled from catalogue
cells automatically provides episode material. The fragment yield of
the pair is guaranteed by construction, not checked after the fact.

---

## 10. Stretto Compatibility

### 10.1 Stretto is a Design Input, Not a Post-Hoc Check

When a stretto entry occurs, the whole texture overlaps with itself.
At the overlap point:

- Voice 1 has subject + CS running.
- Voice 2 enters with the subject at the stretto offset.

The consonance requirements are:

- Subject vs subject at the stretto offset (already checked by
  `count_clean_stretto_offsets`).
- **CS vs incoming subject** at the stretto offset (NOT currently
  checked). This is the missing constraint.
- In 3+ voice stretto: CS vs CS when the second CS arrives.

The CS must be designed for stretto compatibility from the start. The
viable stretto offsets for the subject constrain which CS material can
work. A cell that is consonant with the subject at offset 0 might
produce parallel fifths with the subject at offset 1-beat.

### 10.2 Stretto and Fragmentation

In a tight stretto, the subject doesn't finish before the next entry.
The tail is either abandoned (the entry truncates) or overlaps with the
next entry's head. Bach frequently writes strettos using only the
kopfmotiv — the fortspinnung and kadenz are dropped.

This means the kopfmotiv must be self-sufficient as a stretto cell.
The fragment catalogue should include stretto-truncated versions of the
subject (kopfmotiv alone, kopfmotiv + partial fortspinnung) as
first-class entries.

### 10.3 Horizontal-Shifting Counterpoint (Taneyev)

Taneyev's horizontal-shifting counterpoint formalises stretto. Voice II
enters later by some time offset. The rules are the same as for
vertical shifting — compute the intervals at the overlap points and
check against the Jv table. **Double-shifting counterpoint** combines
vertical and horizontal shifts simultaneously: the CS enters at a
different time AND in a different register. This is exactly what
happens in a real fugue.

The implementation consequence: the consonance check for CS candidates
must test not just at Jv = 0 and Jv = −7, but at each required
(Jv, time-offset) combination. The compound interval table (§6.4)
extends to include the horizontal dimension.

---

## 11. Sequenceability

### 11.1 The Requirement

Episodes are built from diatonic sequences — the subject+CS material
transposed stepwise, repeated at successive pitch levels. If the pair
produces parallel faults when transposed by a second, sequences are
impossible and half the episode vocabulary is dead.

### 11.2 Scoring

`score_pair_sequenceability` counts the number of distinct generic
intervals between subject and CS on strong beats (0–5, capped at 5).
More intervallic variety on strong beats means the pair survives
sequential transposition better — consecutive identical perfect
intervals are the sequencing hazard.

Note: the earlier approach of transposing both voices by the same
diatonic amount and checking for parallel faults was broken — generic
intervals are invariant under equal transposition, so the result was
always 0 or 5.

**Invention gate:** pairs with sequenceability = 0 are hard-rejected
for inventions (episodes depend entirely on sequences). Fugues are
unaffected — they have stretto, fragmentation, and other episode
devices.

### 11.3 Voice Exchange (Stimmtausch)

A specific baroque technique where the two voices swap their material:
what was in the soprano appears in the bass, and vice versa. If the CS
is built from subject fragments, voice exchange comes naturally: any
cell can be assigned to either voice. The catalogue should tag each
cell with its original voice, and the episode builder should be free
to assign it to either voice.

---

## 12. Cell Compatibility Table

### 12.1 The Problem

The cell catalogue (§9) extracts every contiguous sub-sequence and its
transforms. The initial implementation extracted 3-5 note subsequences
spanning as little as 3/16 of a bar, producing ~100+ raw cells. These
are confetti, not episode material. A real baroque episode uses
substantial, recognisable fragments — long enough to carry melodic
identity — assembled into 2-bar sequential units.

### 12.2 Cell Extraction

A cell is a contiguous span of notes from the subject, CS, or answer,
with minimum duration of 3 crotchets (Fraction(3, 4) in whole-note
units). Cells may span zone boundaries. The minimum ensures each cell
is long enough to be melodically recognisable.

Permitted transforms: original and inversion only. Retrograde,
augmentation, and diminution are not used for episode cells — Bach
almost never employs them in sequential episodes.

### 12.3 Episode Block Assembly

An **episode block** is a 2-bar unit assembled by chaining 1-3 cells
whose durations sum to exactly 2 * bar_length. The block is the unit
that gets transposed and sequenced in episodes.

Assembly constraints:
- At each cell join, the last degree of one cell and the first degree
  of the next must differ by at most 2 diatonic steps (boundary
  smoothness). A block with a leap > 2 at any join is rejected.
- Blocks combining cells from different sources (subject + CS) are
  preferred over blocks from a single source.
- Maximum 20 assembled blocks are retained, ranked by boundary
  smoothness then source diversity.

### 12.4 The Sliding-Window Check

### 12.4 The Sliding-Window Check

Take block A as fixed (the dux). Place block B underneath (the comes).
Slide B along in discrete steps — one beat, half bar, full bar — up to
one bar of offset. At each offset, read the vertical intervals at every
common sounding point (D013: common offsets, not attack points alone).
Check:

- No parallel perfect fifths or octaves between A and B.
- Strong-beat intervals are consonant (in the combined safe set for all
  required Jv values).
- Rhythmic attacks are non-coincident on at least 30% of beats (PR-026).

An offset that passes all three checks is a **clean offset** for that
pair at that transposition level.

Now repeat with B transposed: shift B up or down by 1, 2, 3, 4, or 5
diatonic steps before sliding. The result is a matrix per pair:

```
(block_A, block_B) → dict[transposition_level, set[clean_offsets]]
```

A pair with an empty matrix is useless. A pair with entries at multiple
transposition levels and offsets gives the episode planner maximum
flexibility.

### 12.5 Scope of the Check

- **Transposition range**: -5 to +5 diatonic steps.
- **Offset range**: Fraction(0) to bar_length in beat increments.
- **Block set**: only assembled episode blocks (post assembly gate).

For ~20 blocks this produces ~190 pairs × 11 transposition levels × ~4
offsets ≈ 8,400 checks. Each check involves more notes than the old
cell-based version but is still trivial.

### 12.6 Multi-Voice Episodes Are a Planner Problem

A 2-voice episode needs one compatible pair from the vertical table.
A 3-voice episode needs three cells with pairwise-compatible entry
times — but the pairwise offsets are not independent. If voice 0 is
at t=0, voice 1 at t=o1, voice 2 at t=o2, then the offset between
voices 1 and 2 is |o2-o1|, not a free parameter. The vertical table
stores pairwise (transposition, offset) data; it cannot answer
"do these 3 cells work at entry times (0, o1, o2)?" without a search
over entry-time assignments.

Pre-computing "cliques" from pairwise data is wrong: requiring the
same (transposition, offset) for all pairs forces all non-lead voices
to enter simultaneously, which is not real multi-voice counterpoint.
The planner must search over entry times at runtime.

### 12.7 The CellTables

The table is a frozen dataclass stored on `GeneratedSubjectPair`:

```
CellTables:
    cells: tuple[Cell, ...]
    vertical: dict[tuple[int, int], list[CompatEntry]]
    horizontal: dict[tuple[int, int], float]
    episode_fit_cells: frozenset[int]
    best_pair: tuple[int, int]
    best_pair_clean_count: int
```

### 12.8 Rejection Criterion

A pair is rejected at generation time if:

- `len(episode_fit_cells) < 2`: no variety in episodes.
- For inventions: no cell pair clean at transposition ±1.

### 12.9 Two Tables, Not Pre-Assembled Blocks

Cell compatibility and cell chaining are independent questions:

**Vertical table** (`CellTables.vertical`): for every unordered cell
pair (i, j), at every transposition (-5 to +5), at every beat-increment
offset (0 to bar_length) — are they clean when sounding simultaneously?
This answers: can these two cells play in different voices at the same
time?

**Horizontal table** (`CellTables.horizontal`): for every ordered cell
pair (i, j) — what is the boundary smoothness from cell i's last degree
to cell j's first degree? This answers: can cell j follow cell i in the
same voice without a melodic lurch?

The episode planner uses both at runtime. It does NOT receive
pre-assembled multi-bar blocks. It chains cells on the fly to fill
any gap length, consulting the horizontal table for successors and
verifying each new cell against whatever is sounding in the other
voice via the vertical table.

### 12.10 Episode Planning Constraints

These rules were discovered through listening evaluation and are
binding on the episode planner:

**EP-001: No identical-interval pairs.** Two cells with the same
interval sequence (even if their absolute degrees differ) produce
parallel motion when played simultaneously. The planner must reject
vertical pairs where `cells[i].intervals == cells[j].intervals`.
This applies regardless of offset — the parallel character persists
at any time shift.

**EP-002: No fragment tails.** When chaining cells to fill a gap,
the last cell may be longer than the remaining duration. The planner
must NOT truncate the cell into a fragment shorter than a crotchet
(Fraction(1, 4)). Instead, extend the previous cell's last note to
absorb the remaining duration. Tiny tail fragments (semiquavers,
demisemiquavers) at the end of a chained sequence sound like the
music stumbled to a halt.

**EP-003: Offset 0 is valid.** Simultaneous entry (offset 0) is
permitted when the two cells have different interval patterns and
different rhythms. A forced non-zero offset creates an unnatural
stagger. The vertical table already stores offset 0 as a valid clean
offset when the cells pass consonance and complementarity checks.
The planner should prefer offsets that the vertical table reports as
clean, not apply an arbitrary minimum.

**EP-005: No semiquaver endings.** A cell must not end on a note
shorter than a quaver (1/8). The subject may have semiquaver runs
mid-phrase, but extracting a cell that stops after a semiquaver cuts
mid-gesture — the listener hears a pickup that never arrives. The
last note of a cell is its point of arrival; it needs rhythmic weight.

**EP-006: 70% complementarity threshold.** The vertical compatibility
check requires at least 70% of combined attacks to be non-coincident.
At 50%, near-lockstep pairs still passed at offset 0. At 70%, the
worst lockstep pairs are rejected outright; pairs that are rhythmically
locked at offset 0 can still pass at staggered offsets where the
slide naturally breaks coincidence. Empirically, 70% drops only ~2%
of vertical pairs compared to 50% because the offset mechanism
provides the real rhythmic separation.

**EP-004: Rhythmic complementarity survives chaining.** The vertical
table checks complementarity for individual cell pairs. When cells
are chained, the planner must re-verify that the combined voice
rhythms maintain >= 70% non-coincident attacks across the full
episode span, not just within each cell pair. A chain of cells that
are individually complementary may produce lockstep when concatenated
if successive cells happen to align their attacks.

**EP-007: Offset must not exceed half the shorter cell.** The time
offset between voices must leave at least half the shorter cell's
duration as genuine two-voice overlap. An offset that places the
bass entry on or after the soprano's final note produces no audible
counterpoint — the voices are heard sequentially, not simultaneously.
The planner must reject any (cell pair, offset) combination where
`offset > min(dur_A, dur_B) / 2`.

**EP-008: Check consonance during chaining, not after.** The vertical
table validates individual cell pairs. When the planner chains cells
to fill a multi-bar gap, untested intervals appear at cell boundaries
— cell A's successor in voice 0 was never checked against cell B in
voice 1. Post-hoc rejection (build the full episode, then check) is
wasteful and leads to fallback hacks. The planner must verify
consonance incrementally: each time a successor is committed to one
voice, check it against the current state of the other voice before
proceeding. If no successor passes, backtrack to the previous cell
choice. This is depth-first search with pruning, not greedy walk
with fallbacks.

**EP-009: No greedy fallbacks.** When the chaining algorithm cannot
find a consonant successor, extending the last note or reusing the
current cell are both wrong — they mask a path that should have been
pruned earlier. The only correct response to "no successor found" is
backtracking: undo the last committed cell and try the next-best
alternative at the previous decision point. If backtracking exhausts
all options, the episode gap cannot be filled with this cell pair
and the planner must try a different starting pair.

### 12.11 The Cursor-Alternation Algorithm

The episode planner fills a multi-bar gap by maintaining two time
cursors (one per voice) and alternating: whichever voice's cursor
is earlier gets the next cell. At each step, the new cell must be
checked against whatever the other voice is still sounding.

**State.** Two cursors track how far each voice has been filled:

```
v0_cursor: Fraction   # onset of next free position in voice 0
v1_cursor: Fraction   # onset of next free position in voice 1
gap_end:   Fraction   # target: both cursors must reach this
```

**Initialisation.**

1. Skeleton says: "episode, N bars, from_key to to_key, 2 voices."
2. Key path gives the required transposition T.
3. Vertical table lookup: find cell pairs clean at transposition T.
   Filter by EP-001 (no identical intervals) and EP-007 (offset <=
   half shorter cell).
4. Pick cell A for voice 0, cell B for voice 1 at a clean offset O.
5. Set `v0_cursor = 0 + dur(A)`, `v1_cursor = O + dur(B)`.

**Main loop.** Repeat until both cursors >= gap_end:

1. **Pick the earlier voice.** If `v0_cursor <= v1_cursor`, voice 0
   needs extension; otherwise voice 1.

2. **Compute the residual offset.** The other voice is still sounding
   some cell X. The residual offset is how far into X the new cell
   will start:
   ```
   residual = current_voice_cursor - other_voice_last_cell_start
   ```
   This is the offset to use when looking up the vertical table.

3. **Find a successor.** Consult the horizontal table for candidates
   ranked by boundary smoothness from the current voice's last cell.
   For each candidate C:
   - Look up (C, X) in the vertical table at transposition T. Check
     if the residual offset (or a close match) is in the clean offsets.
   - If clean: commit C. Advance the cursor by dur(C).
   - If not clean: try next candidate.

4. **If no candidate passes: backtrack (EP-009).** Undo the last
   committed cell in the current voice and try the next-best
   alternative. If all alternatives at this level are exhausted,
   backtrack one more level. If backtracking reaches the initial
   pair, try a different starting pair.

5. **Tail handling.** When a cursor is within one crotchet of gap_end,
   do not add another cell. Extend the last note to fill the
   remaining duration (EP-002).

**Why this works.** The vertical table was built by checking cells at
every beat-increment offset from 0 to bar_length. The residual offset
at any junction falls within this range (cells are shorter than one
bar typically, and offsets wrap modulo bar_length). So every junction
in the episode reduces to a table lookup — no runtime consonance
computation is needed except to verify the lookup matches.

**The offset is inherited, not chosen.** The initial offset O between
voices is chosen once from the vertical table. After that, the offset
at each junction is determined by the cell durations — it is not a
free parameter. When voice 0 finishes cell A and starts cell C, the
offset between C and whatever voice 1 is sounding is fixed by the
timeline. The planner does not pick offsets after the initial pair;
it verifies the offset that the timeline produces.

### 12.12 Interaction with the Section Plan

The skeleton planner (planner_design.md) assigns each episode a key
path. The episode planner receives:

- The gap (start bar, end bar).
- The transposition per iteration (from the key path).
- The cell tables.

It runs the cursor-alternation algorithm (12.11) to fill the gap.
If the algorithm fails (backtracking exhausted), the failure propagates
upward: the skeleton adjusts the key path, changes the transposition,
or inserts a different section type.

If no compatible pair exists at the required transposition, the failure
propagates upward: the skeleton adjusts the key path or inserts a pivot
episode to change the transposition level.

This upward propagation is the mechanism by which Level 1 constraints
(cell compatibility) influence Level 3 decisions (skeleton structure).
The skeleton is not immutable; it adapts to what the material can do.

---

## 13. What Bad Sounds Like

These are the failure modes a listener hears. Each is tied to a
principle or section of this guide.

- **Parallel thirds/sixths throughout**: technically consonant, but
  the voices are welded together — one line thickened, not two
  independent voices. Violates §7.1 (rhythmic complementarity) and
  Principle 2 (voices in relation).

- **Note-against-note stiffness**: both voices attack on every beat.
  First-species texture. Sounds like a harmony exercise, not music.
  Violates §7.3 (parallel rhythm as a design fault).

- **CS faster than the subject**: the CS competes with the subject
  instead of supporting it. The ear is drawn to the faster line.
  Violates the principle that the CS is slower in some sense (§5.3).

- **CS with no opening identity**: the CS starts with generic stepwise
  motion. The listener cannot recognise it when it recurs. Violates
  §3 (CS kopfmotiv as brand).

- **CS with no harmonic direction**: the CS is a sequence of consonant
  pitches that doesn't go anywhere. No sense of departure or arrival.
  Violates §3.2 (harmonic goal).

- **Pair that fails invertible counterpoint**: the CS clashes when
  the voices swap. Half the piece is broken. Violates §6.

- **Pair that yields no episode fragments**: the CS sounds fine against
  the subject but nothing in it is reusable. Episodes will be generic
  or impossible. Violates §9.7 (shared catalogue).

- **Pair that fails at stretto offsets**: the CS sounds fine in the
  exposition but clashes when stretto entries occur. Violates §10.

- **Aimless stepwise CS**: the CS just walks up or down a scale. No
  contour, no climax, no memorable shape. Violates §4.1 (solo melodic
  quality: climax, step/leap balance).

- **Unprepared dissonances on strong beats**: harsh clashes that aren't
  suspensions. Violates §4.3 (voice-leading and dissonance treatment).

---

## 14. References and Lineage

- **Taneyev, S.** Convertible Counterpoint in the Strict Style (1909).
  The mathematical framework for invertible counterpoint at any shift
  distance. Source of the Jv index, interval tables, and suspension
  compatibility rules (§6).

- **Segall, C.** "Sergei Taneev's Vertical-Shifting Counterpoint: An
  Introduction." Music Theory Online 20.3 (2014). Best secondary source
  for Taneyev's system with worked examples.

- **Collins, D.** "Horizontal-Shifting Counterpoint and Parallel-Section
  Constructions." Music Theory Online 24.4 (2018). Applies Taneyev to
  Bach's Art of Fugue; demonstrates horizontal-shifting counterpoint.

- **Ebcioğlu, K.** "An Expert System for Harmonizing Chorales in the
  Style of J.S. Bach." Journal of Logic Programming 8 (1990). 350 rules
  in 5 viewpoints for chorale harmonisation. Source of the multi-viewpoint
  quality assessment structure (§4). Key insight: constraints alone produce
  valid but dead output; you need heuristics to prefer musical solutions.

- **Open Music Theory.** "High Baroque Fugal Exposition." Pedagogical
  source for CS design rules, including the 7-6 and 2-3 suspension rule
  for invertible counterpoint.

- **Garay Acevedo, A.** "Fugue Composition with Counterpoint Melody
  Generation Using Genetic Algorithms." (2005). GA-based CS generation
  from a fixed subject. Demonstrates that fitness-function design is
  the critical problem.

- **Giraud, M. et al.** "Computational Fugue Analysis." Computer Music
  Journal 39.2 (2015). Formalises what constitutes a CS (recurrence,
  invertibility, motivic relationship to the subject).

- **Bregman, A.** Auditory Scene Analysis (1990). Establishes perceptual
  conditions for stream separation: register, rhythmic independence,
  continuity. Basis for the minimum-separation and complementarity
  requirements (§4.2, §7.1).

- **Schoenberg, A.** Fundamentals of Musical Composition. Source of the
  motivic liquidation concept (§3.1).

- **fragen.py** (Andante codebase). Working implementation of
  fragment-based episode building. Source of the cell extraction,
  chain building, consonance checking, and fragment catalogue
  architecture (§9).
