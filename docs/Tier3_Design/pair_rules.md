# Subject and Counter-Subject: Consolidated Rules

## Status

**Superseded; kept as a historical record (bannered 2026-12-07).** These rules were the
normative rule set of the retired kopfmotiv/CP-SAT subject generator (deleted @`128812bf`,
2026-08-19; `subject_generator_retirement.md`). The live authority for subject and
countersubject legality is `docs/Tier3_Design/counterpoint_solver_legal_set.md`: legality is
the subject-hard set, and preference is the objective. Where this file and the legal set
differ, the legal set governs. Example: PR-004's repeated-pitch cap is HARD here, while the
legal set classes the adjacent-repeat ban as a melodic preference (§1.1) and the library's
one-re-strike bound is an operator-ruled bound (§20.1). The PR tags remain citable as history.

As first written: Normative. Last updated: 2026-03-18. Companion to pair_design.md.

Rules are classified as:

- **HARD**: violation makes the output incorrect. No relaxation.
- **SOFT**: violation makes the output worse. Relaxable under R014
  priority order when hard constraints conflict.
- **PREFERENCE**: biases the search toward musical solutions. Encoded
  as objective terms, not constraints.

Each rule has a tag (PR-nnn for pair rules) and a cross-reference to
the design guide section and, where applicable, to laws.md.

---

## A. Solo Melodic Quality

Applied independently to each voice. A voice that fails these rules
does not sound like a melody when heard alone.

### Hard

**PR-001** No augmented seconds in melody.
Augmented seconds are harmonic intervals, not melodic ones. A melody
containing an augmented second sounds modal or exotic, not baroque.
Cross-ref: §4.1.

**PR-002** No tritone leaps in melody.
A melodic tritone is unstable and unresolvable within a single voice.
Cross-ref: §4.1.

**PR-003** Voice range: every note must fall within the instrument's
register for that voice.
Cross-ref: §4.1, laws L003 (soft hints only — but register is a
physical limit of the instrument, so this is hard).

**PR-004** No more than two consecutive repeated pitches.
Three or more consecutive repeated pitches sound like a stuck note,
not a melody. Exception: opening pedal effect (first bar only).
Cross-ref: §4.1.

### Soft

**PR-005** Steps preferred over leaps.
A melody should have more stepwise motion than leaps. Guideline:
at least 60% steps. Relaxable when the subject's character demands
leaps (e.g., Stolz affect).
Cross-ref: §4.1.

**PR-006** Leap recovery: a leap should be followed by stepwise
motion in the opposite direction.
Two consecutive leaps in the same direction are permitted but rare.
Three consecutive same-direction leaps are a fault.
Cross-ref: §4.1, R014 item 7 (consecutive same-direction leaps).

**PR-007** Single melodic climax per phrase.
Each voice should have one highest point (or one lowest point) that
gives the line shape. A melody that touches its extreme multiple
times wanders aimlessly.
Cross-ref: §4.1.

### Preference

**PR-008** Rhythmic variety: at least two distinct note durations per
voice, three or more preferred.
A voice with all identical durations is monotonous.
Cross-ref: §4.1.

**PR-009** Contrary motion after a leap.
Not just stepwise recovery (PR-006) but specifically motion in the
opposite direction. Strengthens the sense of a controlled line.
Cross-ref: §4.1.

---

## B. Voice-Pair Consonance

Applied to every pair of voices sounding simultaneously.

### Hard

**PR-010** Strong-beat consonance.
At every strong beat where both voices sound, the interval must be
consonant (unison, third, fifth, sixth, octave) — unless it is a
properly prepared suspension (§8, PR-030 to PR-033).
Cross-ref: §4.2.

**PR-011** No parallel fifths in similar motion.
Consecutive strong beats must not both have a perfect fifth with
both voices moving in the same direction.
Cross-ref: §4.2, R014 item 3.

**PR-012** No parallel octaves/unisons in similar motion.
Same rule as PR-011 for octaves and unisons.
Cross-ref: §4.2, R014 item 3.

**PR-013** Weak-beat dissonances must be approached by step and left
by step (passing tones, neighbour tones).
A dissonance leapt to or leapt from is a fault.
Cross-ref: §4.2, R015.

**PR-014** No unprepared strong-beat dissonance.
A dissonance on a strong beat must be a suspension: prepared on the
preceding weak beat as a consonance, held into the strong beat, and
resolved down by step. Appoggiaturas are not used in this system.
Cross-ref: §4.3.

### Soft

**PR-015** Hidden fifths and octaves.
Motion in the same direction arriving at a perfect interval where the
upper voice leaps. Less severe than open parallels. Penalised but
not forbidden.
Cross-ref: §4.2, R014 item 6.5.

**PR-016** Voice crossing.
The CS should not cross below the subject (or above, when inverted).
Brief crossing for a single beat is tolerable; sustained crossing
destroys voice identity.
Cross-ref: §4.2, R014 item 2 (since 2026-10-07 the most expensive
cost a search may pay, never a veto: operator ruling, L004).

**PR-017** Cross-relations.
A chromatic contradiction between simultaneous or consecutive notes
in different voices (e.g., F# in one voice against F natural in the
other). Penalised.
Cross-ref: §4.2, R014 item 4.

### Preference

**PR-018** Minimum sustained separation.
The voices should maintain enough registral distance for auditory
streaming. A sustained separation of less than a fourth risks
perceptual fusion. Prefer a fifth or more as the prevailing distance.
Cross-ref: §4.2.

**PR-019** Contrary motion between voices at strong beats.
When one voice ascends, the other should descend. Not a hard
requirement — oblique motion (one voice moves, the other holds) is
also good. But parallel motion at consecutive strong beats is
penalised even when the intervals are consonant.
Cross-ref: §4.2, §7.

---

## C. Invertibility

The pair must work with voices swapped.

### Hard

**PR-020** At Jv = −7 (invertible counterpoint at the octave): no
fifths between the voices on strong beats.
A fifth inverts to a fourth, which is dissonant above the bass in
two-part writing.
Cross-ref: §6.3.

**PR-021** At Jv = −7: no 4-3 suspensions.
A 4-3 suspension inverts to a resolution that moves toward a more
dissonant interval. Use only 7-6 and 2-3 suspensions.
Cross-ref: §6.6.

**PR-022** Variable intervals must be treated as dissonant.
Intervals that are consonant in the original position but dissonant
in the derivative (or vice versa) must be approached and left by
step in both positions. Never on a strong beat except as a suspension.
Cross-ref: §6.5.

**PR-023** At compound Jv (multiple required shift distances): the
allowed interval vocabulary is the intersection of all interval
tables. An interval that is safe at Jv = −7 but forbidden at
Jv = −11 is forbidden.
Cross-ref: §6.4.

### Soft

**PR-024** Prefer intervals that are fixed consonances at all
required Jv values. Variable intervals (safe at some Jv, not others)
are usable but less robust.
Cross-ref: §6.5.

---

## D. Rhythmic Relationship

### Hard

**PR-025** No identical rhythm with identical pitch direction
(transposition + same rhythm).
This produces pure parallel motion. Forbidden regardless of interval
quality.
Cross-ref: §5.3 strategy 6, §7.3.

### Soft

**PR-026** Rhythmic complementarity score ≥ 0.3.
At least 30% of CS onsets should fall between subject onsets. Below
this threshold, the voices are rhythmically locked.
Cross-ref: §7.1.

**PR-027** After transformation, long notes should fall on strong
beats. A retrograde or redistribution that puts the longest duration
on a weak beat disrupts metric accent. Penalised.
Cross-ref: §7.4.

### Preference

**PR-028** Rhythmic complementarity score ≥ 0.5 preferred.
Higher complementarity produces more independent-sounding voices.
Cross-ref: §7.1.

**PR-029** Prefer augmented or redistributed rhythm over identical
rhythm. Even with inverted pitch, identical rhythm produces
note-against-note stiffness.
Cross-ref: §7.3.

---

## E. Suspension Chains

### Hard

**PR-030** Suspension preparation: the note must be consonant on the
weak beat preceding the suspension.
Cross-ref: §8.1.

**PR-031** Suspension resolution: must resolve down by step to a
consonance. No upward resolution. No resolution by leap.
Cross-ref: §8.1.

**PR-032** When invertibility at Jv = −7 is required: only 7-6 and
2-3 suspension types are permitted. No 4-3 suspensions.
Cross-ref: §6.6, §8.2.

**PR-033** Suspension dissonance must fall on a strong beat. A
dissonance held into a weak beat is not a suspension — it is an
error.
Cross-ref: §8.1.

### Preference

**PR-034** Suspension chains should appear in the CS fortspinnung
zone, not throughout. A CS that is all suspensions is as monotonous
as one that is all steps.
Cross-ref: §8.4, Principle 8.

**PR-035** The CS kadenz may use a single suspension resolving into
the cadence formula.
Cross-ref: §8.4.

---

## F. Fragmentation and Cell Quality

### Hard

**PR-036** Pitch adjustment of cells: maximum displacement is 1
diatonic step per note.
A pitch nudged by a third is a different note — the contour changes.
Cross-ref: §9.5.

**PR-037** Pitch adjustment must preserve contour: the sign of each
interval must not change. If the original cell goes up-down-up, the
adjusted cell must go up-down-up.
Cross-ref: §9.5.

**PR-038** Adjustment threshold: if more than one-third of a cell's
notes need adjustment, the cell does not fit at this alignment.
Reject it.
Cross-ref: §9.5.

### Soft

**PR-039** Chain boundary smoothness: the last degree of one cell and
the first degree of the next should be connected by step or small
leap (≤ 3 diatonic steps).
Cross-ref: §9.3.

**PR-040** No cadential gestures mid-chain: a cell whose final note
is long (cadential broadening) should not appear in the middle of a
chain. It sounds like the music stopped and restarted.
Cross-ref: §9.3.

### Preference

**PR-041** Prefer chains that combine cells from different sources
(e.g., subject head + CS tail) over chains repeating the same cell.
Source diversity creates more interesting textures.
Cross-ref: §9.3.

**PR-042** Prefer cells that are recognisable transformations of the
subject's kopfmotiv. The listener should hear the connection.
Cross-ref: §5, §3.

---

## G. Stretto Compatibility

### Hard

**PR-043** CS vs incoming subject at each required stretto offset:
no parallel fifths or octaves.
The CS must be consonant not only with the subject at offset 0 but
also with a new subject entry at each stretto offset.
Cross-ref: §10.1.

**PR-044** In 3+ voice stretto: CS vs CS at the stretto offset must
also be free of parallel faults.
Cross-ref: §10.1.

### Soft

**PR-045** The kopfmotiv, heard alone, should be self-sufficient as
a stretto cell. It should begin on a chord tone, have a clear
contour, and not require the fortspinnung to make musical sense.
Cross-ref: §10.2.

### Preference

**PR-046** Prefer pairs where the kopfmotiv is clean at 3+ stretto
offsets. More offsets = more options for the skeleton planner.
Cross-ref: §10.2.

---

## H. Sequenceability

### Hard (invention only)

**PR-047a** For inventions: sequenceability score must be > 0
(at least 2 distinct generic intervals on strong beats). A pair
with score 0 cannot support sequential episodes. Fugues are exempt.
Cross-ref: §11.2.

### Soft

**PR-047** The full subject+CS pair should have 3+ distinct generic
intervals on strong beats (sequenceability score ≥ 3).
Cross-ref: §11.2.

### Preference

**PR-048** Prefer pairs with 4+ distinct strong-beat intervals.
More variety = richer episode vocabulary.
Cross-ref: §11.2.

---

## I. CS Structure and Identity

### Soft

**PR-049** The CS must have a recognisable opening gesture (CS
kopfmotiv) that brands it. The listener must be able to identify
the CS on every recurrence.
Cross-ref: §3.

**PR-050** The CS must have a harmonic goal — a directed trajectory
complementary to the subject's. The two trajectories together should
outline a complete harmonic progression.
Cross-ref: §3.2.

**PR-051** The CS must be derived from the subject by transformation,
not invented independently. The transformation must be audible — the
listener should hear the connection to the subject.
Cross-ref: §5.

**PR-052** Motivic liquidation: the CS kopfmotiv zone is the most
motivically strict. The fortspinnung zone is freer. The kadenz zone
may use conventional formulae unrelated to the subject.
Cross-ref: §3.1.

### Preference

**PR-053** The CS opening gesture should differ from the subject's
opening in both rhythm and contour. If the subject opens ascending,
the CS should open descending or static. If the subject opens with
short notes, the CS should open with longer ones (or vice versa).
Cross-ref: §3, §7.

**PR-054** Prefer CS derivation by inverted augmentation as the
default strategy. Contrary motion comes from inversion; rhythmic
independence comes from augmentation.
Cross-ref: §5.3 strategy 1.

---

## J. Global Pair Quality

### Soft

**PR-055** Episode fragment yield: the pair must produce at least 10
validated two-voice fragments from the shared catalogue.
A pair that yields fewer than 10 fragments will starve the episode
builder of material.
Cross-ref: §9.7, §4.4.

**PR-056** The pair must work in both voice positions (subject above
CS, and CS above subject) without any hard-rule violations.
This is the summary consequence of the invertibility rules (§C) —
stated here as a global gate.
Cross-ref: §6.1.

### Preference

**PR-057** Prefer pairs with higher episode fragment yield. More
fragments = more variety in episodes.
Cross-ref: §9.7.

**PR-058** Prefer pairs whose harmonic trajectories are complementary:
one voice outlines tonic-to-dominant, the other dominant-to-tonic
(or similar contrary harmonic motion).
Cross-ref: §3.2, §4.4.

---

## Summary Index

### Hard Rules (15)

| Rule | Category | Summary |
|---|---|---|
| PR-001 | Melody | No augmented seconds |
| PR-002 | Melody | No tritone leaps |
| PR-003 | Melody | Voice within register |
| PR-004 | Melody | Max 2 consecutive repeated pitches |
| PR-010 | Consonance | Strong-beat consonance |
| PR-011 | Consonance | No parallel fifths |
| PR-012 | Consonance | No parallel octaves/unisons |
| PR-013 | Consonance | Weak-beat dissonance by step |
| PR-014 | Consonance | No unprepared strong-beat dissonance |
| PR-020 | Invertibility | No fifths at Jv = −7 |
| PR-021 | Invertibility | No 4-3 suspensions at Jv = −7 |
| PR-022 | Invertibility | Variable intervals treated as dissonant |
| PR-023 | Invertibility | Compound Jv: intersection of tables |
| PR-025 | Rhythm | No transposition + same rhythm |
| PR-030 | Suspension | Preparation must be consonant |

| PR-031 | Suspension | Resolution down by step |
| PR-032 | Suspension | Only 7-6, 2-3 at Jv = −7 |
| PR-033 | Suspension | Dissonance on strong beat |
| PR-036 | Fragment | Max 1 step pitch adjustment |
| PR-037 | Fragment | Contour preservation |
| PR-038 | Fragment | Reject if > 1/3 notes adjusted |
| PR-043 | Stretto | CS vs subject at stretto offsets |
| PR-044 | Stretto | CS vs CS at stretto offsets |

### Soft Rules (16)

| Rule | Category | Summary |
|---|---|---|
| PR-005 | Melody | Steps preferred (≥ 60%) |
| PR-006 | Melody | Leap recovery |
| PR-007 | Melody | Single melodic climax |
| PR-015 | Consonance | Hidden fifths/octaves |
| PR-016 | Consonance | Voice crossing |
| PR-017 | Consonance | Cross-relations |
| PR-024 | Invertibility | Prefer fixed consonances |
| PR-026 | Rhythm | Complementarity ≥ 0.3 |
| PR-027 | Rhythm | Long notes on strong beats |
| PR-039 | Fragment | Boundary smoothness |
| PR-040 | Fragment | No cadential gesture mid-chain |
| PR-045 | Stretto | Kopfmotiv self-sufficient |
| PR-047 | Sequence | Pair clean at 3+ transpositions |
| PR-049 | CS structure | Recognisable opening gesture |
| PR-050 | CS structure | Harmonic goal |
| PR-051 | CS structure | Derived from subject |
| PR-052 | CS structure | Motivic liquidation |
| PR-055 | Global | Fragment yield ≥ 10 |
| PR-056 | Global | Works in both voice positions |

### Preference Rules (11)

| Rule | Category | Summary |
|---|---|---|
| PR-008 | Melody | Rhythmic variety (2+ durations) |
| PR-009 | Melody | Contrary motion after leap |
| PR-018 | Consonance | Sustained separation ≥ fifth |
| PR-019 | Consonance | Contrary motion at strong beats |
| PR-028 | Rhythm | Complementarity ≥ 0.5 |
| PR-029 | Rhythm | Prefer augmented/redistributed rhythm |
| PR-034 | Suspension | Chains in fortspinnung zone |
| PR-035 | Suspension | Single suspension at kadenz |
| PR-041 | Fragment | Source diversity in chains |
| PR-042 | Fragment | Recognisable subject transformation |
| PR-046 | Stretto | Kopfmotiv clean at 3+ offsets |
| PR-048 | Sequence | Pair clean at 4+ transpositions |
| PR-053 | CS structure | CS opening contrasts subject |
| PR-054 | CS structure | Prefer inverted augmentation |
| PR-057 | Global | Higher fragment yield preferred |
| PR-058 | Global | Complementary harmonic trajectories |

---

## Relaxation Order

When soft constraints conflict, relax in the order defined by R014 in
laws.md. The pair-specific relaxation priority (most protected first):

1. Hard rules — never relaxed
2. Voice crossing (PR-016) — the most expensive cost, never a veto (2026-10-07)
3. Parallel perfect intervals (PR-011, PR-012) — last resort
4. Cross-relations (PR-017) — relax before parallels
5. Invertibility variable intervals (PR-024) — relax before cross-relations
6. Hidden fifths/octaves (PR-015) — relax before variable intervals
7. Leap recovery (PR-006) — relax before hidden intervals
8. Step preference (PR-005) — first to relax
