# Bob -> Chaz checkpoint — v1 calibration batches

## v1.5 close-out (2026-06-12, output/v1_5) — AWAITING SIXTH LISTENING

v1_5_plan N1-N8 executed. S1 audition verdict (operator, in chat):
bias 0 "not bad, a3 and b3 are repeated too often"; 0.25/0.5/0.75
all "nice" and alike; 1.0 "arpeggios are original but tessitura is
a bit wide". RULED: gesture_pool_bias = 0.5 (the plateau midpoint),
landed in sg_tunables.yaml. The batch is cut with it; one subject in
five is gesture-born (C_7: triadic_leap_fill), the rest won as plain
v8 candidates from gesture-altered pools (Am_99's selection was
untouched — byte-identical to the N6 batch).

RE-CUT after #0024 (operator pre-listening note: "C_42 bars 10-13
solo is too long ... more or less in all the pieces" — the follower's
episode grids were truncate-only while the leader's extend, so the
lower material ran out and tails went solo for up to 4.5 bars). Fixed
at source; every piece's longest one-voice span is now exactly the
2-bar exposition statement (by design). The denser tails also retired
C_13's interior parallel (errors 6 -> 5).

Dashboard (errors gate per criterion 2; stepw from census_compare
vs output/n6_check):

```
seed  bars  notes  errors  warns  smooth  stepw0        stepw1        mean_iv
42    32    303    1       10     0.467   0.45->0.44    0.46->0.48    3.66
7     32    268    1       17     0.557   0.50->0.54    0.53->0.53    3.60
13    33    309    0       12     0.615   0.53->0.64    0.50->0.55    3.38
99    30    245    0       8      0.477   0.50->0.50    0.42->0.43    3.94
2026  31    288    3       9      0.466   0.31->0.47    0.32->0.44    4.07
```

**Bob (from the files, confidence flagged).** The smoothest batch yet
— C_13 at 0.615 and a 3.38 mean interval is genuinely walking music,
and Am_2026, last batch's craggiest piece, gained a tenth-and-a-half
of stepwise share in the right hand (high confidence: arithmetic).
The two-voice fabric no longer thins: every span now carries both
hands to its boundary, and the only solo left anywhere is the
opening subject statement, as the form intends (high confidence:
coverage is measured). C_7 opens with the leap-and-fill arpeggio
gesture the operator liked at audition — how it lands in context is
the sixth listening's question (low confidence: imagined sound). The
remaining blemish: in the minor piece the two hands collide — twice
they land ON THE SAME KEYS and march together (bars 6 and 17, unison
parallels), once in plain octaves (bar 13). Unisons in a two-voice
texture read as the texture momentarily collapsing to one voice; the
ear will catch it (high confidence: the pitch data is unambiguous).

**Chaz (brief).** 5 errors batch-wide, one class: D013 parallels at
sixteenth offsets INSIDE episode bodies (three on Am_2026, incl.
class-0-at-distance-zero unison pairs; one each on C_42/C_7), filed
as finding #0023 with the suspected mechanism (the soft leader-aware
fallback prices parallels instead of blocking them; unison verticals
are excluded at knots but not free positions). The N6 seam contract
HELD — zero seam-class errors; the end-side vetoes fired and are
traced. #0024 (the solo tails) is fixed at source in the same prep:
_follower_rep_grid extends the follower's closing spans exactly as
the leader's always were; its fixture is falsifiability-verified
against the pre-fix renderer. Deterministic: seed-42 re-cut
hash-equal. Criterion-2 zero-error acceptance is NOT met pending
#0023; the sixth listening proceeds with the dashboard visible.

## FIFTH LISTENING — operator verdict (2026-06-12, v1_3 vs v1_4 A/B)

v1_4 preferred on ALL FIVE seeds: Am_99 better, Am_2026 better,
C_7 slightly better, C_13 better, C_42 better. Criterion 5 passed
relative to v1_3 — the v1.4 levers (planing fix, tessitura ceiling,
dotted snap, figuration draw, leap diet) all bought audible ground.
No new defect notes beyond the interim ones already recorded below
(cadence airtime, bass floor, C_7 tritone vertical) — those plus
subject quality remain the v1.5 agenda.

## v1.4 close-out (2026-06-12, output/v1_4)

v1_4_plan M1-M8 executed. OD-2 audition verdict (operator, in chat):
the four candidate subjects are "all equally bland (and quite
poor)" — the leap diet moves the census, not the quality; S=40/L=10
landed on the census tiebreak (operator-ruled). Subject QUALITY is
the v1.5 headline (gesture vocabulary; see v1_5_plan draft). The
operator's interim notes on the v8_reference audition batch (same
pipeline, old weights) are recorded here as binding input:

1. Too many cadences (Am_99 bars 11-12/14/21-22; C_7; C_13).
   Chaz: within the v1.3 budget (3 interior) but each close occupies
   3-4 bars of airtime (prep pedal + 2-bar stamp + entry); the
   punctuation-to-fabric ratio is the complaint, not the count.
   Structural ruling needed (budget and/or prep length) — v1.5.
2. Bass too low (Am_99 19/26/29; Am_2026; C_7). Chaz: confirmed in
   the v1_4 artifacts — voice 1 minima 30/36/38/40/35 per piece;
   the M3 tessitura ceiling makes wide lines overflow DOWNWARD and
   the keyboard has no planning floor. Symmetric tessitura_low —
   v1.5.
3. C_7 bars 15-16 "weird intervals" (v8_reference artifact). Chaz:
   the #0017 re-derived knots exclude octave classes but admit the
   tritone vertical (B5 over F4 at 15.25, 18 semitones, inside the
   Am dominant area): harmonically warranted, audibly exposed.
   Candidate filter should treat the tritone like class 0 — v1.5.
4. Am_2026 bars 16-17 "superb rhythm" (positive; dotted-snap fix +
   figuration zone).

Dashboard (errors gate per criterion 2; warnings inform):

```
seed  bars  notes  errors  warns  smooth  stepw0  stepw1  mean_iv
42    32    276    2       5      0.447   0.468   0.424   4.32
7     32    275    3       15     0.490   0.503   0.475   3.91
13    33    299    1       12     0.524   0.562   0.481   3.67
99    30    237    1       16     0.430   0.456   0.398   4.47
2026  31    255    1       19     0.424   0.464   0.381   4.08
```

**Bob (from the files, confidence flagged).** The lines walk at
last: every piece's stepwise share is up (batch 0.40 -> 0.46;
mean interval down on all five, seed 13 from 4.59 to 3.67 — high
confidence, it is arithmetic). The new subjects are smoother but,
per the operator's own ear, not better tunes — blandness was never
the leap count; that reckoning is v1.5's. The episode surfaces no
longer photocopy: 118 figure selections across 15 distinct figures
(the draw + Rule of Three working; the argmax played the same three
figures forever). No planing, no tresillo, no tessitura squeaks
anywhere in the batch (high confidence: census, traces and pitch
extrema agree). What the ear will catch next: the closes still
take too much airtime, and the left hand digs to the keyboard's
bottom keys in the minor pieces (low confidence on how damaging;
the operator already flagged both).

**Chaz (brief).** Errors 8 batch-wide, identical count to v1_3 but
now a SINGLE class: every error is a cadence/section-seam parallel
(#0008 class 5; seed 7 carries 3). The exordium range class is
retired (M3), unwarranted_chromatic/cross_relation/voice_crossing
all zero, range faults zero. Warnings rose (67 vs 52) — new
subjects, new seams; all dashboard-tier. Deterministic: the full
batch re-cut hash-equal (same machine state; #0020 caveat stands).
Figure traces (D003) name every selection. The seam-parallel class
is now the whole criterion-2 gap and needs the seam contract
(#0008 resolution path item 2) — proposed for v1.5.

AWAITING FIFTH LISTENING: output/v1_4/*.mid (A/B against
output/v1_3 and output/od2_audition/v8_reference).

## Fourth listening — operator notes (2026-06-11, output/v1_3, partial)

Operator observations:
1. invention_C_7 bars 14-16: strange harmony.
2. invention_C_7 bars 24-25: out of tessitura.
3. invention_C_13 bar 4, last right-hand note: out of tessitura.
4. invention_C_13 bar 8: curious rhythm.
5. General: more stepwise motion wanted — possibly caused by jumpy
   subjects?

### Chaz — diagnosis (from the artifacts)

1. **C_7 14-16 = parallel-tenth planing (finding #0017).** The N4
   unison-knot mitigation shifted the locked follower a third down:
   octave doubling became four strict parallel tenths per bar
   (faux-bourdon), with a ninth on a beat at 15.2 and F naturals
   against the Am v slot. The shift treated the symptom; the disease
   is the CONTOUR LOCK — skeleton lower knots that copy the upper
   line, leaving the solver no freedom when densely knotted.
2. **C_7 24-25 = F6 at the instrument's last key (finding #0018).**
   The stretto lead rides C6-D6-F6; F6 = MIDI 89 = the range
   ceiling. Legal, hence no fault — but the arc apex (80th
   percentile of the FULL rh compass) plus contour overshoot camps
   the climax on the instrument's top keys.
3. **C_13 bar 4 = G6 = MIDI 91, literally out of range** — the
   piece's [error] range fault; the v1-era exordium octave-picker
   escape (#0008 class 1: collision cost 1000 vs ceiling excess
   50/st). Folded into #0018: the planner treats the absolute
   compass as the budget; Bach's keyboard tessitura tops near D6.
4. **C_13 bar 8 = the dot without its snap (finding #0019).** The
   dotted diminution emits 3/16+1/16 pairs; _extend_grid stretches
   the repetition's LAST position to the next beat — when that is
   the 1/16 short, the figure degenerates to 3/16+3/16+2/16, a
   tresillo crossing the beat.
5. **Stepwise motion — measured.** Steps (<= 2 st) are 31-46% of all
   melodic moves per voice; leaps of a fourth-plus are 37-52%. Bach
   inventions run roughly 60-75% stepwise. The SUBJECTS are the
   worst offenders (bars 1-2: 22-45% stepwise) and their statements,
   sequenced fragments and interlocked CS lines propagate the
   profile — the operator's hunch is correct. But the accompanying
   lines are leapy too (31-44%), so the generator is not the sole
   source: the sg objective REWARDS leaps (LEAP_BONUS 20, now
   exposed in data/rules/sg_tunables.yaml) and under-delivers the
   affect's step_bias (Klage asks 0.60, its subject delivers 0.22),
   while episodes inherit jumpy knots and have too few free
   positions between them to fill with steps. The standing todo
   item — Andante's 28K diminution table for the episode solver —
   is exactly the fill-leaps-with-steps machinery.

Findings #0017/#0018/#0019 filed (open). Remediation NOT drafted
into a plan yet — stepwise calibration (sg tunables + diminution
import) is a v1.4-scale conversation.

### Bob — on the v1_3 batch (operator-requested; read C_7 and C_13
in full, the others by their flagged places, dashboards and the
interval census)

Verdict first: the five pieces are at last five PIECES — different
lengths, different roads, closes that arrive from somewhere — and
the minor ones no longer lie about their key. What stands between
this batch and music I would sign is now mostly LINE: too many
leaps, and in the worst places the two hands move like one hand
photocopied at the tenth.

Pass one (perceptual, confidence flagged):
- The breaths, the prepared closes, the leaning suspensions and the
  minor-mode colour all survive the rebuild (high confidence — same
  devices, new geometry). C_7 remains the best tune; its new
  passing modulation through D minor at bars 18-23, swerving
  instead of closing, is the most grown-up stretch of form the
  system has produced (high confidence on the geometry; the charm
  is interpretation).
- C_7 bars 14-16: the hands lock into parallel tenths and march —
  organ registration, not a duet (high confidence: four exact
  tenths in bar 14 alone, and a ninth leant on at bar 15 beat 2
  that nothing prepares or excuses). The operator's "strange
  harmony" is this: planing, plus bass notes that argue F major
  while the piece is in A minor.
- C_7 bar 24-25 and C_13 bar 4: both pieces SQUEAK. C_13's G6 is
  past the instrument entirely (the fault list agrees); C_7's F6
  sits on the very last key. A harpsichordist's eyebrow rises
  above D6 (high confidence: the notes are in the files; the
  eyebrow is professional experience).
- C_13 bar 8: the right hand stumbles — long-long-short where the
  ear expects the snap of long-SHORT. It reads as a habanera
  dropped into Bach (high confidence on the durations).
- The leap census (numbers, not taste): one move in three is a
  step; in Bach it is two in three. The subjects leap most (C_42's
  opener still spans two octaves in two bars), and everything
  downstream quotes them. But I must be precise where the operator
  asks: the jumpy subjects are the SEED of it, not the whole crop —
  the counter-lines and episodes leap nearly as much, even where
  the solver was free to walk. Two levers, not one: subjects that
  sing (the generator currently REWARDS leaps and ignores its own
  step-bias promise), and episodes that fill their leaps with
  passing motion (the diminution vocabulary the todo list has been
  promising the episode solver since June 10th).
- Voice balance: accompanying voice lighter in every piece; no
  chattering (pass).

Pass two (names): bars 14-16 are fauxbourdon where invention style
wants invertible counterpoint; the bar-8 figure is a corrupted
dotted diminution (3+3+2 tresillo); the register complaints are
tessitura, not legality — the era's keyboard writing treats c'''
as air to visit, not to live in; the leap census is a step-bias /
diminution-density calibration, squarely a knobs matter now that
the generator's weights live in YAML where the operator's lab can
reach them.

Bob's fix order, by ear: (1) the planing — it is the new organum
and it will dominate any listening it appears in; (2) the leap
diet — subjects first (step bias up, leap reward down, audition in
the lab), episodes second (diminution fill); (3) the tessitura
ceiling; (4) the dotted snap — small, but it is the kind of detail
that separates a Kapellmeister from a machine.

## Addendum: v1.3 form-variety batch (2026-06-11, output/v1_3)

v1_3_plan executed in full (N1-N7, items 1-11 + the D012 gate
package): seed-aware form, cadence budget, coordinated spelling,
register identity, severity tiers with the pedal exemption, minor
DC, fugue_2 repaired (#0016), and the D013 pair gate relocated into
the generator (byte-identical pipeline, ruling B). Same five seeds.

Dashboard (errors gate per criterion 2; warnings inform):

```
seed  bars  notes  errors  warns  smooth  mean_iv  harm_q  key_corr
42    32    282    2       11     0.417   4.46     0.644   0.841
7     32    289    1       11     0.466   4.15     0.607   0.929
13    33    305    3       9      0.411   4.59     0.603   0.829
99    30    242    1       12     0.358   4.61     0.580   0.833
2026  31    260    1       8      0.349   4.41     0.609   0.924
```

**Acceptance vs the ratified plan — all met.**
- The five PLANS differ: bars 32/32/33/30/31; cadences at
  13/20/26/32 vs 11/17/23/32 vs 10/17/26/33 vs 12/15/22/30 vs
  9/15/24/31; journey routes seed-selected; treatments differ.
  Bars 33-34 are no longer note-identical across pieces (different
  bar counts alone break the photocopy; voicing follows the moved
  registers).
- Interior cadences: 3 per piece, within the max(1, bars//10)
  budget.
- cross_relation count: ZERO batch-wide (the C_13 bars-17/18 class
  and the Am bar-4 false relation are gone; bar 4 now sounds F-G-A
  natural over the held F, per OD-3 suppress).
- voice_crossing: ZERO; voice 1 above middle C drops from ~40%
  (v1_2 Am_2026) to 11-23% with maxima 69-76 (was 86) — treble
  excursions are incidental, the duet reads as a duet.
- Deterministic: re-run hash-equal .note and .mid.
- Errors: 8 total across the batch (v1_2 carried 65 undifferentiated
  faults). Residual error classes: the seed-13/42 exordium range
  squeak (#0008 class 1) and isolated cadence-seam parallels
  (#0008 class 5) — the two surviving #0008 classes, now countable
  on one hand.

**Chaz (brief).** All v1.3 levers verified in traces: L1 SeedForm
lines; per-seed cadence geometry; L2e unison-knot frame shifts
(the organum class now renders as parallel thirds/sixths — seed 42
dropped 9 errors to 2 on this alone); zero unwarranted_chromatic /
cross_relation / voice_crossing; pedal-fourth flags reclassified as
the cadential 6/4 under the amended R015. fugue_2 composes
end-to-end for the first time (Freude/C and Klage/Am, 44-47 bars) —
fugue-quality calibration is untouched territory for a future phase.

AWAITING FOURTH LISTENING:
output/v1_3/invention_C_{42,7,13}.mid + invention_Am_{99,2026}.mid
(A/B against output/v1_2).

## Third listening — operator notes (2026-06-11, output/v1_2, partial)

Operator observations, verbatim in substance:
1. invention_C_13 bars 17-18: odd dissonances.
2. Cadences too frequent — closes at bars 11, 12, 16, 21, 25, 26.
3. All five pieces follow an identical pattern; different seeds
   should produce different styles, rhythms, forms.
4. invention_Am_2026: the left hand often wanders way up into the
   treble stave.

### Diagnosis (from the artifacts)

1. **Bars 17-18 = uncoordinated chromatic spelling at the Am
   inversion entry** (finding #0014). Voice 0 takes the ascending
   melodic-minor form (F#3, G#3) under the grid's `Am V D` slot
   while voice 1 simultaneously sounds C4 against the G# (the
   major/minor clash; C is no tone of E-G#-B) and F natural half a
   beat after the F# (cross-relation). Three mechanisms: spell_line
   raises per voice line with no cross-voice coordination; the
   entry-slot I|V heuristic declares a functioning dominant over
   (inverted) subject content that does not outline V; and no
   checker detects cross-relations (R014 class 4 is in the
   relaxation order but unguarded), so the gate passed the
   candidate.

2. **Cadence density is structural.** One cadence per key arrival +
   the 5-key journey squeezed into the 35%-80% span of 34 bars =
   arrivals every 4-5 bars from bar 13; each spawns a 1-2 bar stamp
   plus a 2-bar entry immediately after. Mid-piece episodes shrink
   to 1-2 bars: the texture that should dominate an invention is
   crowded out by punctuation (stamp-entry-stamp treadmill, bars
   11-26).

3. **The plan layer is 100% seed-blind — and mode-blind.** All five
   pieces (both modes, both affects, both tension curves) cadence at
   exactly bars 12/16/21/26/34 and enter at exactly bars
   1/3/13/17/22/27/29. total_bars is the genre constant, the journey
   is the genre constant, arrival bars are fixed proportions, the
   tension curve is sampled at the same bars, so cadence types,
   treatments and section geometry are identical piece to piece;
   only the subject pair varies. A005 assigns RNG to the planner —
   the planner currently uses none. Seed-to-seed variety requires
   seed-derived structural decisions (bar count, journey selection,
   arrival jitter, entry scheduling), all still deterministic per
   seed (criterion 1).

4. **Voice 1 has no register identity (finding #0015).** In
   Am_2026, 50 of voice 1's 127 notes sit above middle C (peak D6);
   at the bar-22 entry BOTH voices interlock in E5-D6. Chain of
   four causes: `pl_anchored_octaves` ranks the CS's vertical
   anchor target ABOVE its own register (the register is only a
   tiebreak when a target is given); the arc sends climax-region
   leads to the right-hand apex and the 9-step anchor follows them
   up; the hard range is the full instrument span (S001 ruling), so
   D6 in the left hand is legal; and no checker detects crossing or
   register identity, so the gate accepts interlocked candidates.
   The "left hand in the treble" is the audible sum.

Disposition: remediation drafted as v1_3_plan.md — NOT ratified, NOT
executed. #0014 filed (open) for the bars-17/18 class; #0015 filed
(open) for the register-identity class.

### Bob — full assessment of the v1_2 batch (operator-requested)

Verdict: the first pieces of the project that breathe, lean, and
prepare their arrivals — spoiled by all five wearing the same suit,
and by one genuine howler in the shop window of both minor pieces.

Pass one (perceptual, file-grounded, confidence flagged):
- Every piece and every entrance takes a breath before speaking
  (high confidence: first onsets 0.0625/0.125; same lift at bars 13,
  17, 22, 27, 29). Half the old plod is gone.
- Every full close is EARNED: the bass settles on one low note for
  two bars while the treble works above, with a chromatic tilt in
  the second-to-last bar (high confidence: G3 held at 31-32 in all C
  pieces, E3 in both Am). Closes descend upon us instead of
  arriving.
- The minor pieces finally taste of minor (G# leaning into A,
  major-tasting C area, B-flats and a bright C# around D minor).
  Am_99 is the better piece; bar 10's falling B-A-G-F over a held
  low E is the loveliest bar in the batch.
- THE HOWLER: both Am pieces, bar 4 beat 1 — the right hand sings
  F# (rising F#-G#-A, correctly) while the left SIMULTANEOUSLY holds
  F natural a tenth below, for half a bar (high confidence; same
  disagreement at C_13 bars 17-18 and quietly at Am_2026 bar 24).
  The two hands disagree about the key in bar FOUR, in the
  exposition. Simultaneous false relation; fatal at that address.
- The sameness is worse than uniform structure: bars 33-34 are
  NOTE-FOR-NOTE IDENTICAL in all five pieces; the three C pieces
  share identical bars 11-12, 21, 24, 25-26; C_7 and C_13 share
  bars 14-16 nearly verbatim. The subjects differ agreeably (C_42
  the wide fanfare, its answer still squeaking at G6 in bar 4; C_7
  the stepwise singer; C_13 the declaimer) but the punctuation is
  photocopied. Five siblings; one tailor; one pair of shoes.
- Am_2026 bars 22-23/29-30: both hands huddle in one high octave;
  the duet collapses (already #0015).
- Suspensions sit late in phrases now, leaning and falling by step
  (medium confidence on the chain effect at tempo). The mid-stream
  twitching is gone.
- Voice balance (mandatory check): accompanying voice lighter than
  the subject voice in every piece (123-134 vs 152-168 notes),
  nothing under a semiquaver. Pass.

Pass two (names): proper anacrusis; dominant pedal points with V/V
intensification (the flagged fourths are the cadential 6/4 over the
pedal — side with the music, not the fault list); a correct
deceptive cadence in D minor (A -> Bb); textbook ascending melodic
minor; the bar-4 clash is a simultaneous false relation; the
identical closes are one cadential formula rubber-stamped with one
voicing.

Bob's fix order, by ear: (1) the false relations — bar 4 is the
piece's handshake; (2) the photocopied cadences — vary voicing,
octave, approach, anything; (3) the huddling hands. The
form-sameness is the composer's fault, not the performer's: these
five are one piece in five costumes until the plans themselves
differ.

---

## Addendum: v1.2 functional-harmony batch (2026-06-11, output/v1_2)

The ratified v1_2_plan executed in full (M1-M7): HarmonicGrid
planned and consumed, OD-1/B2 leading tones, dominant preparation
with bass pedals, V/V at the final close, suspension zone+chains,
CS suspension weights live, entrance anacrusis, harpsichord program.
Batch: 3 C major (Freude/arch, seeds 42/7/13) + 2 A MINOR
(Klage/episodic, seeds 99/2026) — the operator's requested example
split; the minor pieces exercise the leading-tone machinery.

Dashboard:

```
seed  bars  notes  faults  smooth  mean_iv  harm_q  key_corr
42    34    295    18      0.413   4.61     0.665   0.802
7     34    300    21      0.486   3.98     0.587   0.899
13    34    299    13      0.477   4.23     0.603   0.873
99    34    275    7       0.367   4.80     0.609   0.891
2026  34    281    6       0.369   4.94     0.617   0.884
```

**Bob (perceptual, brief — confidence flagged as ever).** Every piece
now BREATHES at its entrances: a sixteenth or eighth of air, then
the subject kicks in off the beat (high confidence — first onsets
0.0625/0.125 in the files). Every full close is PREPARED: the bass
stops walking and sits on the dominant for one or two bars while the
upper voice works above it, the second-to-last preparation bar
tilting chromatically (the V-of-V) before the formula lands (high
confidence: held bass notes of 3/4-bar-plus before every PAC). The
minor pieces finally sound MINOR and arrive places: G-sharps lean
into A at the half-closes and the final close, the C major area
sounds major, Dm sounds like Dm (19 and 13 accidentals per Am piece,
zero unwarranted by the new checker). Whether the pedal closes read
as gravity or as the bass falling asleep is for the ears; my wager
is gravity, since the upper voice keeps moving. The C pieces keep
their stretti and inversions; seed 42 still refuses every treatment
(all statements — its subject is the stubborn one of the litter).
Suspensions now cluster late in phrases instead of twitching
mid-stream (interpretation from tie placement; 35-54 notes of 3/8+
per piece).

**Chaz (architectural, brief).** All Phase H/R levers verified in
traces: L2h grid lines per slot (PD|D half-bar acceleration in every
approach bar), `V/V D prep` once per piece, L2e dominant-pedal lines
(3-4 segments per piece, lower voice after the role swap),
first-onset breath at every subject entrance, zero
unwarranted_chromatic batch-wide (the grid warrant and the spelling
agree). Fault total 65 (C: 52, Am: 13 — the minor pieces are the
cleanest yet composed): spacing and strong-beat fourths over the new
pedals dominate; the pedal fourths are the cadential 6-4 idiom the
checker does not yet exempt (D012 scoping decision for the
criterion-2 discussion). Three latent minor-mode defects were found
and fixed by this pass (#0010 fragmentation overlap, #0011 inversion
register crash, #0012 parallel-major tonic) plus the audible #0013:
every previous batch rendered its Am-area episodes in A MAJOR — part
of the "new-age" wash was that bug, now gone (C-42 key_corr 0.776 ->
0.802 from the fix alone). DC fires at bar 26 in all three C pieces;
in the minor journeys no arrival meets the DC row (minor arrivals
are HC by the type table) — cadence variety in minor is a calibration
lever for after the listening.

AWAITING THIRD LISTENING:
output/v1_2/invention_C_{42,7,13}.mid + invention_Am_{99,2026}.mid
(harpsichord program now stamped; A/B against output/v1_1).

---

## Second listening — operator verdict (2026-06-11, output/v1_1 vs output/v1)

Operator verdict, verbatim:

> "Toy inventions, perfectly listenable, formally correct. Subjects
> chase fairly well. Suspensions are there but not very daring. I
> don't feel tension (could be the mechanical MIDI). The occasional
> syncopation is nice but a little out of character for inventions.
> Some pieces have something new-age I can't put my finger on. None
> could be Bach, barely baroque. All rather plodding, lack punch."

The v1.1 devices registered (subjects chase = stretto/inversion live;
suspensions audible; trillata close noticed as formally correct), but
none moved the criterion-5 needle. The ceiling the operator is hearing
is no longer rhetorical — it is harmonic.

### Diagnosis (agreed in chat 2026-06-11)

1. **"Something new-age" = aeolian modality + pandiatonic drift.**
   Two co-causes. (a) L007/L010 confine raised 6/7 to cadential
   contexts, so every minor-key span runs natural minor between
   cadence stamps — the aeolian wash is the law operating as written.
   (b) Ruling 5 makes harmony emergent from sequential transposition:
   no functional root motion exists anywhere except the cadence
   templates, and nothing in the bass argues a progression. Both are
   design floors, not bugs; the second listening is the evidence
   ruling 5 said would justify the HarmonicGrid phase.

2. **"Plodding, lack punch" = no anacrusis, uniform harmonic rhythm,
   cold closes.** Every kopfmotiv template in
   data/rhetoric/km_rhythm_templates.yaml starts on the downbeat, so
   every subject, answer, and entry lands flat-footed. Harmonic
   rhythm is uniform wall-to-wall. Cadences are stamped with no
   dominant preparation — the pedal_dominant treatment
   (data/treatments/treatments.yaml) has never been reachable.

3. **"Suspensions not daring" = singles, scattered.** The episode HC1
   license admits isolated suspensions wherever the solver finds
   them; there are no chains (7-6 sequences over consecutive strong
   beats) and no pre-cadential concentration. The CS suspension
   weights (data/rules/cs_weights.yaml) remain at zero per
   wire-but-zeroed.

4. **"Syncopation out of character" = the tie license fires
   anywhere.** The same HC1 license that creates suspensions creates
   free mid-phrase syncopation in tension-neutral zones. Restricting
   it to pre-cadential zones and chains keeps the device and drops
   the anachronism.

5. **MIDI confound — real but secondary.** Mechanical rendering
   flattens felt tension, but a harpsichord has no dynamics either;
   the deficit above survives the confound. The .mid files currently
   carry the default piano program; stamping a harpsichord program is
   proposed as score-level designation (S001 boundary question —
   operator decision logged in v1_2_plan.md).

Disposition: programme drafted as v1_2_plan.md (Phase H HarmonicGrid,
Phase R rhetoric calibration) — NOT ratified, NOT executed. Awaiting
operator ratification in chat.

---

## Addendum: v1.1 tension-pass batch (2026-06-11, output/v1_1)

Operator verdict on the v1 batch: "Kapellmeister, faultless harmony,
but incredibly boring — missing surprise and tension." The v1.1 pass
(v1_1_plan.md items 1-4) re-ran the same five seeds with the tension
machinery live.

Dashboard:

```
seed  bars  notes  faults  smooth  mean_iv  harm_q  key_corr
42    34    300    15      0.413   4.70     0.682   0.774
7     34    302    16      0.481   3.98     0.600   0.903
13    34    300    9       0.450   4.32     0.626   0.869
99    34    324    14      0.335   4.85     0.680   0.899
2026  34    270    11      0.395   4.06     0.704   0.884
```

**Bob (perceptual, brief).** The pieces now DO things. Stretto entries
at bars 22 and 27 (the subject chasing itself at three beats'
distance), inverted entries in the development, tied notes leaning
into strong beats and falling away (the suspensions — finally some
planned friction), every piece refusing to close at bar 26 (the
deceptive swerve into the tonic return), and the final close of every
piece is now the brilliant trill formula instead of the plain stamp.
Whether the surprise reads as wit or as roughness is exactly what the
second listening must judge: harmonic quality dipped (more planned
dissonance) and the hard-fault count rose 44 -> 65, mostly spacing
and dissonance around the new devices.

**Chaz (architectural, brief).** All four levers verified live in the
traces: L2d shows admitted stretto/inversion entries with statement
fallbacks where the realisation gate refused (e.g. seed 42 bar 13);
`L2 Cadence bar 26 Dm DC` in all five; trillata note-counts in the
final two bars; 3/8+ tied durations crossing strong beats in
episodes. The fault increase concentrates where #0008 predicted:
seams around the new entry types and episode spacing. The
wire-but-zeroed CS weights (data/rules/cs_weights.yaml) remain at
zero — the CS lines themselves are unchanged v8 output.

---

# v1 calibration batch (2026-06-10, output/v1) — original checkpoint

Batch: `briefs/v1_freude_c.yaml`, seeds 42 / 7 / 13 / 99 / 2026.
Artifacts: `output/v1/invention_C_<seed>.{note,mid,trace}` +
`batch_summary.txt`. All five: 34 bars, 4/4, C major, two voices,
deterministic (same brief+seed reproduces byte-identical files).

Dashboard (ruling 7 — informational, nothing gates on it):

```
seed  bars  notes  faults  smooth  mean_iv  harm_q  key_corr
42    34    303    12      0.395   4.78     0.696   0.741
7     34    330    6       0.481   4.15     0.663   0.894
13    34    318    8       0.466   4.42     0.610   0.839
99    34    333    10      0.333   4.99     0.683   0.882
2026  34    268    8       0.345   4.19     0.734   0.879
```

---

## Phase 1 — Bob (perceptual only)

I read the five `.note` files. Confidence is stratified: interval and
rhythm observations are high confidence (they are in the file);
anything about felt tension or character is inference and flagged as
such.

**The batch as a whole.** Every piece opens the same honest way: the
subject alone, the answer below it with the counter-line above, then
the texture starts travelling — episodes that sequence the head
figure downward, punctuated by half-close formulas, a tonic return,
and a proper two-bar close. The shape reads as an invention. What
varies between seeds is the subject's temperament, and it varies
agreeably much.

**Seed 7** has the best tune of the five (high confidence on the
interval data, and I'd wager on the sound too): a held C that breaks
downward by step — F, E, D, C — with a little escape-note kick back
up to B, then a second bar that climbs through D and F before
settling. It sings. Smoothest of the batch, narrowest mean interval.
Its blemishes: in the bar-17 and bar-22 regions the two hands drift
nearly three octaves apart (the texture momentarily reads as two
unrelated solos — interpretation, but the gap is in the file), one
hard clash on a strong beat at bar 25, and at bar 27 the top line
falls off a cliff into the final statement — a three-octave plunge
between phrases that no listener will hear as voice-leading.

**Seed 13** opens declamatory: C6 at the very top, sweeping down
nearly two octaves across the two bars — a preacher of a subject.
The counter-line crowds it less than the others. Its second bar of
the exposition pushes the upper voice to a squeak (G6 region) over a
low answer — four octaves of daylight at bar 4, beat 4 (high
confidence; it is the widest single moment in the batch).

**Seed 42** is the fanfare: steps, then a leap chain C-G-D6 in bar 2.
Widest texture overall and the weakest sense of staying in C
(key correlation 0.74 vs 0.88-0.89 for the others — it wanders, or
rather its registers do). In the bar-15 episode the two voices lock
into bare octave doubling for three beats — organum where counterpoint
should be (high confidence: the pitches are identical an octave
apart, moving together).

**Seed 99** chatters: fourteen subject notes, the restless one of the
litter (smoothness 0.33, mean leap 5 semitones). Its development has
the most strong-beat collisions (four), including naked fourths that
sit unresolved on the beat (high confidence). If any piece of the
five sounds anxious rather than joyful, it is this one
(interpretation).

**Seed 2026** is the miniature: 268 notes, compact arch-shaped
subject, the best vertical sonority of the batch (harm_q 0.73). Two
strong-beat clashes in its development; otherwise the quietly
competent sibling.

**What the whole batch needs, by ear priority:**
1. The hands drift too far apart in developments and around the
   mid-piece half-closes — the texture stops being a duet.
2. Strong beats in episodes occasionally carry unprepared seconds,
   fourths, sevenths — passing logic landing on the beat.
3. Two seam phenomena: register cliffs between sections (seed 7 bar
   27) and octave-doubled episode stretches (seed 42 bar 15).
4. The closes themselves are clean but arrive abruptly from whatever
   register the previous section occupied.

## Phase 2 — Chaz (architectural only)

Bob's observations map to code as follows. The `.trace` files carry
the full plan and per-section dispatch (D003); fault coordinates
below are from the `Faults:` blocks.

1. **Hands drift apart / mid-piece gaps.** Cause: register targets
   are computed per voice with weak coupling. Locations:
   `episode_planner._compute_register` (per-voice centring from
   instrument centres; coupling added 2026-06-10 only bounds register
   EDGES, not solved pitches), `arc_planner.register_target` (upper
   apex at the 80th percentile of the right hand). The episode
   solver's spacing guard `episode_solver.hard_constraint_cost` HC2
   compares pitch levels across two different anchor frames, so true
   distance is under-constrained. Fix path: shared anchor frame for
   HC2, plus a sounding-distance term in the transition cost. Finding
   #0008 class 3.

2. **Strong-beat dissonance in episodes.** Cause: the solver's
   chord-tone constraint admits the fourth (degree-class table) and
   knot positions land passing tones on strong beats after rhythm
   transforms shift the grid. Locations:
   `episode_renderer._harmonic_context_for_repetition` (chord tones
   per repetition), `episode_solver.chord_tone_cost` (cost, not
   gate, and CHORD_TONES includes the fourth's degree against some
   numerals). The piece gate counts class 5 dissonant
   (`PIECE_CONSONANT_SEMITONE_CLASSES`); the solver does not. Fix
   path: align the solver's strong-beat consonance set with the
   checker's. Finding #0008 class 3.

3. **Seam phenomena.** No mechanism passes one section's closing
   sonority to the next renderer; each section is locally clean
   (R016-bounded) but the checker walks common offsets across seams.
   Locations: `driver.compose` (renders sections independently),
   `entry_planner._build_entry` (anchor search scores the entry in
   isolation), `cadence_planner._octaves_for` (cadence registers from
   the arc, blind to the preceding bar). The bar-15 octave doubling in
   seed 42 is the episode follower solver locking to the leader at
   pl-distance 0 in its own frame —
   `episode_renderer._resample_to_grid` + follower knots at unison
   pitch levels. Fix path: a seam contract (previous closing sonority
   as renderer input) and a non-unison constraint between follower
   and leader at common offsets. Finding #0008 classes 2 and 4.

4. **Exposition outliers (seed 13 bar 4, seed 42 bar 4 G6/91).**
   Cause: `exordium_writer._find_safe_octave` weights collision
   (1000) and crossing (500) far above ceiling excess (50/st) and gap
   excess (100/st); with a wide subject the CS escapes upward.
   Location: `src/exordium/exordium_writer.py` penalty table. Fix
   path: rebalance or replace with the PL-anchored scheme used by
   entries. Finding #0008 class 1.

5. **Wide-subject admission.** Seeds 42/99 pass the driver's
   13-diatonic-step span cap at exactly the cap;
   `driver.MAX_LINE_SPAN_DIATONIC` is the lever if Bob's verdict
   after listening is that the wide subjects cannot be textured.

Status of the hard-fault gate: 44 faults across the batch (6-12 per
piece), all in the four classes above; zero faults from entries,
cadence stamps in isolation, and the pair itself (the driver's
D013/R015 pair gate rejects intrinsically faulty pairs — operator
decision on moving that gate into the generator is logged in
workflow/todo.md).
