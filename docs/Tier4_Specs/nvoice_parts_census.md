# The parts census: operational definitions

The measurement behind the parts-based N-voice core (`docs/Tier3_Design/nvoice_parts.md`; operator ruling
2026-09-28). Tool: `tools/research/nvoice_parts_census.py` (`propose` / `census`); data: `data/selection/formations.yaml`
(which movements, which formation, which instruments), the production `data/formations/_pair_relations.yaml` (the
fusion and collision definitions' thresholds, shared with the checker since the parts core's K9d) and the reviewed
`data/selection/part_map.yaml` (which actuator is which part); output: `data/mined/nvoice/parts_census/census.yaml`. Every section number the
tools cite (S1-S9b) is a section of this document.

Status: Phase A, 2026-09-28. These definitions were fixed before the census ran. A definition changed
after seeing a number is a new definition, stated as such with its reason in S9; the text above S9 is the
CURRENT definition, and S9 says what changed from the first one and why. The
thresholds are data, not code: `data/selection/formations.yaml` -> `census:`, except the seven the fusion and
collision definitions read -- `coincidence_tolerance`, `doubling_pc_share`, `proximity_semitones`,
`fused_coverage_min`, `fused_sync_min`, `fused_semblant_min` and `sustained_fusion_bars` -- which moved at the parts
core's K9d, values and types unchanged, into the production `data/formations/_pair_relations.yaml`, read through its
src loader (`common.pair_relations_load`), so the checker's part kinds (`part_fusion`, `part_collision`;
`docs/Tier3_Design/nvoice_parts.md` S5.4) read the very copy this census does. Changing `coincidence_tolerance` or
`doubling_pc_share` there changes the proposer's output (S1's doubling): re-run `propose` and re-review every
`review: auto` entry. The values below are the ones the first run uses.

Time is in WHOLE NOTES from the movement start, the unit every N-voice tool already reads (`tNote.Offset`
for canonical; for legacy, the clock rule of S1 Refusal). A beat is the metre's denominator unit (1/den), or
in a compound metre (6/8, 9/8, 12/8, 6/4 -- a numerator above 3 divisible by 3) the dotted unit of three of
them; a bar is num/den. Bars are 1-based in every report, and bar 1 is the bar holding the first onset: a
count-in bar in which no part sounds is not the music's.

## 1. Part, body, formation

- **Actuator.** One producer of sound in the SOURCE file: a `tActuator` row (canonical) or a `tTrack`
  row with notes (legacy). `tActuator.ordinal` / `tTrack.number` is file order, never register.
- **Part.** One line of the SCORE that one performer, or one hand, plays: what the census measures.
  A part is made of ONE actuator, named in the committed part map. Part identity comes from the map,
  never from pitch rank: a part keeps its name when it crosses another.
  An actuator that is not a part is one of:
  - `doubling` of part P: the actuator and P double one another DIRECTLY. A doubles B when at >= 95% of
    A's onsets B has an onset within one 32nd, and at those coincident onsets A's top pitch class equals
    B's top pitch class in >= 90% of cases (an exact or octave duplicate of B's line). Doubling edges
    group actuators; each group's representative is its single-line copy, then its fullest, then the one
    nearest the other lines' register; a member is dropped only when it and the representative are
    joined by an edge either way, and a member joined only through a third actuator stays a line. A
    reviewer may also drop a registration copy (an organ mutation a twelfth above) as a doubling, with
    the evidence written in.
  - `realisation`: a KEYBOARD actuator whose onsets are chords of >= 3 notes in >= 30% of cases, in a
    formation with a continuo keyboard. The figured-bass realisation is harmony, not a line. "Chordal"
    never applies to a string or wind actuator: the violin of BWV 1014.1 has double stops and stays a
    part. Where the formation types no line (a `bind_all` class with a continuo keyboard), the test
    applies to every actuator: a string or wind line never attacks three-note chords that often.
  - `stray`: fewer than `stray_notes_below` (16) notes: no line.
  - `empty`: no notes.
  - `unresolved`: the reviewer could not assign it. Its movement is refused, never measured half.
- **Body.** The performer who produces a part. Two parts share a body iff one player plays both: the
  two hands of one keyboard; the manuals and pedal of one organ. Separate instruments are separate
  bodies, INCLUDING identical instruments (two violins are two players). Body is a column of the part
  map, never inferred from an instrument name.
- **Division.** Inside one keyboard body, the manual or pedal a part is played on, where the source
  says so (the organ trio sonatas: manual I, manual II, pedal). It exists so that "is a manual a body?"
  is a measured question and not a coding decision: a pair of parts is classed three ways,
  - `distinct`: different bodies;
  - `shared_split`: one body, different divisions;
  - `shared`: one body, one division (two hands on one manual, or one hand's two lines).
- **Formation.** The class of the ensemble: which parts, on which bodies, with which instruments.
  Classes: `trio_sonata`, `obbligato`, `two_manual`, `strings_4`, `concerto`, `orchestral_suite`,
  `orchestral_suite`, `satb_chorale`, `chorale_obbligato`, `satb_motet`, `open_score` (ambiguous or
  unscored), `keyboard_baseline`, and each legacy DB as its own composer. Membership is data (`formations.yaml`), selected by catalogue fields, never by
  instrument rows (M011; the instrument rows are MIDI programs and are wrong for 1014-1019).
- **Refusal.** A movement is refused, with its reason in the report, when: its part map has an
  `unresolved` actuator; it has fewer mapped parts than its formation declares (the census reports
  it as `reduced`, e.g. BWV 1048.1's four actuators for nine string parts); it has no metre; or a legacy
  numerator-1 signature stands in for one; or a legacy PART's placement strays from its file's raw clock
  by more than one attack's tolerance (a 32nd). A metre CHANGE is read (a piecewise bar clock), not
  refused. A legacy track whose every raw onset lies on a 384th-of-a-whole grid (within a quarter step) is
  placed on that raw clock; a live-played track, whose raw onsets are off every grid, is placed at its
  quantised onsets plus its modal raw-to-quantised shift, and its worst stray is recorded. All S9
  revisions.
- **Aux part.** A body's second written line where the score has one (a keyboard's second right-hand
  line, a thorough-bass beside the bass viol): measured in pairs, never a lead candidate.

## 2. The time base the pair measures read

- **Slice.** The union of every part's onsets cuts the movement into slices [t_i, t_{i+1}). A
  slice's weight is its duration.
- **A part's pitch in a slice.** The highest pitch the part sounds at t_i, a note sounding from its
  onset to min(onset + gate, the part's next onset) (the existing `Stream` geometry). A part that
  sounds nothing at t_i is silent in the slice.
- **Both-sounding time** of a pair: the weight of the slices in which both parts sound.

## 3. Crossing

- **Signed interval** of a pair (a, b) in a slice: d = pitch(a) - pitch(b).
- **Home order** of the pair over the movement: the sign of the time-weighted median of d over
  both-sounding time. When the median sits on or straddles a unison (its lower and upper values do not
  share a sign), the side the pair spends longer on decides; then the parts' overall median pitch; then
  map order. It is antisymmetric (the pair read the other way round gets the other sign), a fact about
  this movement, never a rank.
- **Inverted slice:** d has the sign opposite to the home order. d = 0 is a **unison slice**, neither.
- **Inversion share:** inverted time / both-sounding time. It lies in [0, 0.5]; 0.5 means the pair
  has no home order at all, which is what "equal parts" looks like.
- **Crossing:** a maximal run of inverted slices. Slices in which either part is silent neither break
  nor extend it; a both-sounding slice in home order ends it. Its **length** is its inverted time in
  beats.
  - **passing:** shorter than one beat;
  - **held:** one beat up to a bar;
  - **exchange:** a bar or longer (the pair has traded register positions).
- **Crossing rate:** crossings per 10 bars of both-sounding music.
- Every crossing figure is reported per pair TOPOLOGY (`distinct` / `shared_split` / `shared`), never
  pooled across topologies.

## 4. Closeness and fusion

- **Within-octave share:** both-sounding time with |d| <= 12, over both-sounding time. This is the
  measure `recorder_trio`'s refusal used (0.875 for its top two parts).
- **Fused bar** (a pair, a bar): all four hold.
  1. Both parts sound for >= 75% of the bar.
  2. Onset synchrony: >= 80% of the union of their in-bar onsets are common (within a 32nd).
  3. Proximity: |d| <= 12 throughout their both-sounding time in the bar.
  4. Semblant motion: where both move at a common onset, they move in the same direction in >= 80%
     of cases (a pair with no common moves in the bar fails this condition).
- **Doubled bar** (S9 revision): a bar in which both parts cover >= 75% and sound the SAME PITCH CLASS for
  >= `doubling_pc_share` (0.90) of their both-sounding time. It is one line on two instruments (a colla-parte
  unison or octave), counted apart and never a fused bar.
- **Fused span:** a maximal run of fused bars. **Sustained fusion** is a fused span of >= 2 bars:
  "two lines collapsing into one sound for bars on end" in countable form. The checker's `part_fusion` implements
  this definition on this clock (S2), and `sustained_fusion_bars` is every formation's `fusion_max_bars` + 1, asserted
  where the checker builds a formation's scope (K9d). Its per-bar classification agrees with this census's
  (`nvoice_parts_fusion.fusion_rows`) bar for bar on every legacy pair and on 1312 of 1351 Bach pairs; the other
  107 Bach bars are input differences only (this census's 1e-6 slack against six-decimal onsets, which the checker's
  exact arithmetic does not take), so the census's classifier stays its own
  (`data/mined/nvoice/part_kinds_calibration/calibration.yaml`).
- **Identity cues at a crossing.** For each crossing, in the window of one beat either side of its
  first inverted slice:
  - **asynchrony:** the share of the two parts' onsets in the window that are NOT common;
  - **contrary:** whether the two parts move in opposite directions into the crossing, from the
    both-sounding slice just before it (none when that lies outside the window);
  - **one holds:** whether one part has no onset in the window while the other has two or more.
  These are the note-level cues that can keep two same-timbre lines apart when they cross: rhythm
  and motion. Timbre, articulation and pan are not in the notes and are not measured here.

## 5. Lead, turn, hand-off

- **Lead of a bar:** the principal (non-aux) part with the most onsets in the bar, if it has strictly
  more than every other principal part. Otherwise the bar is **shared** (no lead). A bar in which no part has an onset is shared.
  This is onset density only. It is a proxy for "the voice the ear follows" and it cannot see a
  subject statement in long notes; the report says so beside every lead figure.
- **Turn:** a maximal run of bars with the same lead. Shared bars bounded on both sides by the same
  lead are absorbed into its turn. Shared bars between two different leads belong to neither.
- **Tenure:** a turn of >= 2 bars. A part "gets a crack of the whip" in a movement when it holds at
  least one tenure.
- **Hand-off:** the boundary between two consecutive turns with different leads, X (outgoing) to Y
  (incoming), at Y's first bar. It is **marked** by any of:
  - `entry`: Y is silent for at least one beat immediately before its first onset of the turn (a rest
    that may cross the bar line);
  - `yield`: X is silent or holds in Y's first bar (no onset, or one onset);
  - `cross`: the pair (X, Y) has an inverted slice within one bar either side of the boundary;
  - `echo`: Y's first four melodic intervals (exact semitones, sign kept) occur as a contiguous run of
    intervals in X's preceding turn. Exact match makes this a lower bound: a tonal answer is missed.
  A hand-off with none of these is **unmarked**.

## 6. Homes, compass, rests

- **Home** of a part: its time-weighted median pitch over the movement; its **band** is the
  time-weighted 10th to 90th percentile.
- **Compass position:** (home - compass low) / (compass high - compass low), with the compass from
  `data/instruments/<instrument>.yaml` for the instrument the FORMATION names for that part. A legacy
  DB may sit at a transposed concert pitch (Purcell's Fairy Queen reads a semitone low); compass
  figures from a legacy DB carry that caveat.
- **Rest rate** of a part: the share of bars in which it sounds nothing, and the share of its time
  silent. A **rest span** is a run of >= 2 silent bars.

## 7. Populations and the floor

- The unit is the **preferred movement** (the n = 16 floor counts movements). Works are reported beside
  it.
- Every class reports **Bach-only** and **pooled** figures separately, and every legacy DB its own
  figures. Pooling across composers for MINED values needs the operator's ruling
  (`nvoice_readiness.md` :427-429); the census only reports.
- A class clears the floor when it has >= 16 measured (not refused) movements. Below it, the design
  authors the value as a bound and the ear judges.

## 8. Who judges what

- The census measures notes. Whether a crossing between two same-family instruments can be FOLLOWED
  is timbre, which neither the census nor Bob can measure: that is the operator's ear, on the
  reference renders.

## 9. Revisions after the first proposal run (stated, with the reason; no census had run)

- 2026-09-28, `doubling_pc_share` 0.95 -> 0.90. The first `propose` run flagged 40 actuator pairs whose
  onsets coincided at >= 95% and whose pitch classes agreed at 0.90-0.94: continuo instruments and
  colla-parte winds that follow a line with ornaments and octave leaps (BWV 1046.2's bassoon, cello,
  violone and harpsichord bass: onsets 1.00, pitch class 0.94). They are one line to the ear, and at
  0.95 each would have been measured as a separate part with no crossing and total fusion. Pairs at
  0.85-0.89 stay flagged for review.
- 2026-09-28, NEW flag `sparse part`: a template-bound part with fewer than `sparse_part_share` (0.25)
  of the fullest part's onsets is flagged. BWV 1015.4's 34-note actuator 2 took `rh` by source order
  while the real right hand (1140 notes) was left unresolved; the flag keeps such a binding from
  passing as `auto`. Not raised in `bind_all` classes, where every surviving line is a part anyway.
- 2026-09-28, the READER, two corrections found while reviewing the first proposals (no census had run).
  (a) A metre change is read as a piecewise bar clock (`nvoice_parts_piece.bar_lines`), not refused:
  refusing cost 27 movements, most of them encodings (an anacrusis written as a one-bar metre then the
  real metre at bar 1; a same-metre row placing the pickup; a change after the last note), and the
  corpus's own bar column already follows that clock. (b) Legacy tracks are placed on the raw clock:
  the quantiser shifted each track separately (Handel Op.3/2: tracks 1 and 3 by 0.75, 2 and 4 by 0), so
  quantised onsets alone misalign parts; four files had been refused for it.
- 2026-09-28, after the FIRST CENSUS RUN, the fusion measure: a **doubled bar** is counted apart from a
  fused one (S4). The first run's longest fused spans were read pair by pair before any change: of the ten
  longest, five were pairs sounding one pitch class 0.84-1.00 of the time (BWV 1051.2, 1046.4's four
  continuo basses, 1080.6's duplicated lines, 228.1's colla-parte instruments, Vivaldi RV120's unison
  violins) -- orchestration, one line on two instruments, which the fusion conditions (synchrony,
  proximity, semblant motion) all pass by construction. The other five (BWV 227.1 at 0.31, 1067.1 at 0.71,
  1049.3's two recorders at 0.63, RV158 at 0.70, 1041.1 at 0.56) are two lines moving together and stay
  fused. The threshold is the doubling one already fixed (`doubling_pc_share`), so no new number was
  introduced. No BACH figure of the trio, obbligato, two-manual or keyboard classes moved by more than 0.01
  of fused-bar share; the legacy trio's bass~continuo pairs did (Purcell 0.545 -> 0.057, Telemann 0.208 ->
  0.125): the keyboard's thorough-bass doubling the bass instrument, which is exactly the case.
- 2026-09-28, a clarification, not a change: in a `bind_all` class (concerto, suite, chorale, motet,
  open score) the formation does not type its lines, so the realisation test applies to EVERY actuator. A
  string or wind line never attacks three-note chords on 30% of its onsets; a keyboard does. The code did
  this from the first run.
- The first census run also exposed three SOURCE faults, decided in the reviewed map (`review: checked`,
  reason in `note:`), not in any definition: BWV 227.1's file holds the whole motet (474 bars, eight
  metre changes) under the opening chorale's catalogue entry -- it would have been 474 of the chorale
  class's 1070 bars; BWV 248.9 is a 3-bar fragment; BWV 248.12 carries alto and tenor on one actuator.
  All three are refused. BWV 1080.6's file holds its four lines twice; the copies are merged.

## 9b. Revisions after the METHOD VERIFICATION (2026-09-28; one independent verifier, its report in the session)

The verifier's own reader, straight from canonical.db, reproduced the pair geometry to the last digit
(BWV 525.1 manual pair 0.2096, 1039.1 0.2927). It found these, all fixed before any figure was reported:

1. **Legacy clock.** The premise of the first revision -- one raw-to-quantised shift per track -- is false: in
   Handel HWV313/1 track 1 the shift is 0.75 for 103 notes and 0 for 63, and 1961 of 66,749 legacy part
   notes were misplaced by a 32nd or more. Replaced by the grid rule (S1 Refusal). Measured on every legacy
   part: all but the live-played tracks lie on the grid; the live-played ones stray at most by their jitter.
2. **Doubling through a third actuator.** Union-find over one-directional doublings, with "any note of a
   chord" as the match, made BWV 244.54's soprano and bass copies of the alto and tenor (through the
   organ's dyads) and dropped 1066.6's oboe 2. Replaced by top-against-top matching and the direct-edge rule
   (S1). The 0.90 threshold is unchanged.
3. **Selection.** BWV 1041.1's file holds the whole concerto (three movements); 230.1's holds the Alleluia
   that 230.3 counted again; seven "chorales" carried trumpets, horns, timpani or free strings, supplying 222
   of the class's 324 pairs (now the class `chorale_obbligato`); 1050.2's harpsichord hands were two bodies.
   All corrected in `formations.yaml` or the reviewed map. Added: obbligato 1020 and 1031 (doubtful
   attribution), organ trios 583-586 and the Leipzig trios 655, 660, 664. Left out, with the reason written
   in the file: the keyboard concertos 1044 and 1052-1065 (each keyboard's hands need review).
4. **By-name pooling in untyped classes.** A `bind_all` class names lines by actuator ordinal, so per-part
   homes and lead shares pooled basses with altos. Those blocks are now omitted there, and every class also
   reports MOVEMENT-BALANCED shares beside the pooled ones (a thirteen-part chorale weighed 78 pairs).
5. **Home order at a unison median** returned the majority side as "inverted" (1039.2: 0.464, true 0.436), and
   was not antisymmetric. Fixed (S3).
6. The beat unit in compound metre, the leading silent bar, nearest-rank quantiles (they read one rank high),
   two thresholds that were code (`sustained_fusion_bars` now read; `cue_asynchrony_min` 0.5 now data), the
   contrary cue's anchor, the `entry` wording, BWV 529.2's manuals named the wrong way round, and this
   document's drift (`stray`, `aux`, the removed `continuo_bass`) -- each fixed as stated above.
7. Known, and caught by review rather than by rule: a doubling group of an organ's 8' and 4' copies can keep
   the 4' (the "nearest the other lines' register" rule). It fired once, in BWV 655, where an unrecognised
   quint mutation (a copy a twelfth above, never the same pitch class) pulled the reference register up; the
   reviewed map keeps the 8' line and drops both copies, with the evidence written in. No other census file
   carries a 4' copy (every other two-manual file has 16' and 8' pedal copies, or unison manual copies).
