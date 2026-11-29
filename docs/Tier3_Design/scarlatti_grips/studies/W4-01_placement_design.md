# W4-01 -- Where Scarlatti strikes chords: the study design

2026-10-10. The operator, hearing G3d.2a/2p: *"it's unclear why chords are struck where they are, seems random"*. It
is random: the grip planner walks a per-sonata stay/enter chain that reads only a bar's rhythm (design.md S6.4). This
study asks what in the music decides where a chord is struck, on **all 69 sonatas, every metre, every note** (inner
voices included), from the experts' hand-verified labels. Reusable code: `analysis_toolkit.md` beside this file.

## Prior results (not re-proved)

- Phrase position and place in the form barely move the chord rate (W1-07 e, W1-02); cadence arrivals carry LH chords
  about half as often as other downbeats (3/8, W1-02).
- Persistence is strong (P(chord bar | chord bar) 73.5% vs 11.7%, RH 3/8), and a restated figure keeps its chord
  slots 75.4% of the time against 16.5% under a new figure (W1-07 e) -- measured on the TOP line, previous bar only.

So the open question is what STARTS and ENDS chording, and whether chording belongs to the MATERIAL. Two
instruments, one per half of that question: a fuzzy point-set pattern discoverer for the material (Part A) and a
discriminative context miner for whatever material does not explain (Part B).

## Definitions

- **Staff**: the actuator; upper = higher mean pitch. **Onset**: a (staff, tick) with at least one note (same-pitch
  duplicates and zero-gate rows dropped). **Chord onset**: >= 2 distinct pitches at it. Reported split by release:
  lockstep (one release) vs two-voice (W2-01's classes).
- **Point**: every note, `(tick, staff, local diatonic level)`. The level is the note's scale step in the LOCAL key in
  force (`tScoreChord.key_pc` / `key_minor`, the expert's), octave included; a chromatic note takes the scale step
  below and is flagged. A restatement in another key is then a translation by a whole number of steps (often 0 or a
  multiple of 7): the dominant-key rhyme of a binary half matches without a chromatic search.

## Part A -- Fuzzy pattern discovery: is chording a property of the material?

1. **Seeds (exact).** SIA -> SIATEC per sonata on the points (both staves, the staff a coordinate that does not
   translate), cut and weighted as `tools/research/toccata_siatec.py` does (Forth & Wiggins 2009). Minimum size and the gap
   are parameters; seeds are built on the single-pitch skeleton of each onset (its lowest and highest pitch) so that a
   restatement that adds or drops a chord tone still seeds.
2. **Fuzzy occurrences (partial matching).** For each seed shape S, every translation (dt, dp) that maps at least
   theta of S's points onto notes (Ukkonen, Lemstrom & Makinen's P2: one vote per point pair, a translation's votes
   its matched points) is an OCCURRENCE with similarity = matched / |S|. theta swept (0.5-1.0); onsets exact,
   pitches exact in local diatonic steps.
3. **Families.** Seeds whose occurrence sets overlap (Jaccard over covered onsets >= a threshold) merge into one
   family (Collins et al. 2013's categorisation, by overlap rather than fingerprints).
4. **The measure.** Each occurrence pair aligns ONSETS (the onsets of matched points). For every aligned onset pair,
   chord status on each side. Reported:
   - agreement (both chord or both single) against a null: the same staff's onsets at the same metric position, drawn
     at random within the sonata (permutation, 400 trials, `analysis.series_null` convention);
   - agreement by similarity bin (does closer material keep closer chording?);
   - by family role: binary rhyme (the two halves), immediate repetition, sequence leg, distant return;
   - **the payoff:** in time order, the share of chord onsets (and of chord PASSAGE STARTS) whose aligned onset in an
     EARLIER occurrence was a chord -- how much of "where" the material already decided; and the complement: chord
     onsets in material heard for the first time, which Part B must explain.
5. **Validation.** Per-sonata breakdown (a few sonatas must not carry it); seeds and parameters fixed before the
   measure; a shuffled-pitch control (points with pitches permuted within each onset grid position) to show the
   families are music, not chance alignments.

## Part B -- Context miner: what decides chording in new material?

Per onset, a wide description from the expert layers and the notes, each also read one onset, one beat and one bar
earlier and later: the label in force (root relative to the local key, chord type, inversion, applied or not,
changes), harmony changing here and beats since / until the change, distance to the next cadence and its type, the
phrase marks, the key area (home / away, relation), metric position, note value, each pitch's role (chord tone or
not, `tNoteRole`), the line's leap or step in and out, register, the other staff at the instant (striking or holding,
its pitches, running or sustained), and this staff's chord state before (enter / stay / exit split).

A discriminative search over conjunctions of one to three such conditions (beam search, minimum support across >= N
sonatas), scored by lift over the base rate within its enter / stay / exit context; kept only if it replicates on
held-out sonatas (leave-one-sonata-out) and beats a block-shuffled null that keeps each sonata's chord runs;
subsumed patterns pruned. Output: a ranked list with lift, support, sonatas, and (sonata, bar) examples to read in the
score. numpy only (no new packages). Run on all onsets, then on Part A's first-occurrence onsets.

## Deliverables

- `src/analysis/pattern/` (library: points, SIA/SIATEC, partial matching, families, the context table and miner;
  tests with hand-built point sets that must and must not match) and `tools/research/scarlatti_chord_placement.py` (the run,
  read-only on the DB, under the machine lock if pooled).
- `W4-02_placement_findings.md`: the measurements, headline claims in the studies' JSON form, then an independent
  verification pass.
- No engine change until the findings are read and a design for the planner follows from them.
