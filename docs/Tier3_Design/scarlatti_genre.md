# The `scarlatti` genre — a keyboard sonata in two repeated halves

Status: STUDY DONE (first and second pass, 2026-10-08); R7 decided 2026-10-09 (§5: A004 kept, halves written
once), so G1-G3 are open to build and G4 waits on his ear. Programme:
`docs/Tier3_Design/dcml/dcml_programme.md` S8. The operator's words (2026-10-08): *"the idea is to create a sonata
genre using scarlatti data"*, *"let's call the genre scarlatti"*.

The genre is named for its corpus, not for a composer's pieces: R10 holds as everywhere -- study -> rules -> compose,
and composing never reads a named sonata. M009/M010: no source module is named `scarlatti`; what is built is named for
what it does (a binary form, a modulation plan, a keyboard texture).

## 1. The corpus

`corpus/scarlatti.db` (dcml_programme.md S7): the canonical schema, 69 sonatas from K 1-100 with every chord, local
key, cadence and phrase boundary labelled by hand (DCML, standard 2.3.0, reviewed), two staves each (one actuator per
hand). Tier 2 is TRANSCRIBED from the experts (`method = 'dcml'`); the given facts are `tScoreMeasure` (the repeat map),
`tScoreChord`, `tScoreMark` (cadences, phrases).

**What it is not:** K 1-100 are EARLY sonatas -- K 1-30 the *Essercizi* (1738) -- and the late paired sonatas
(K 300-555) are absent. A rule mined here is a rule of the early style; a property this study reads weakly (the rhyme,
§2.3) may be a property of the sample, and is said so where it matters.

## 2. The study (read from `scarlatti.db`, 2026-10-08)

### 2.1 Size and metre

Median 70 bars (quartiles 46 / 70 / 114; range 22-247). Metres: 3/8 23, 4/4 17, 2/4 10, 3/4 9, 12/8 5, 2/2 4, 6/8 1
-- the quick triple metres dominate.

### 2.2 Form: two repeated halves, a real modulation between them

68 of 69 are two repeat-marked halves (the repeat map, `tScoreMeasure.next`). The first half is 40-54% of the
length (deciles; median 47%): the halves are near-equal, B slightly the longer.

Where the first half closes, by the experts' local key and the degree of its last chord:

| home | A closes | n |
|---|---|---|
| major (32) | in V, on its tonic | 31 |
| | in I, on V (a half close) | 1 |
| minor (36) | in v, on its tonic | 13 |
| | in ♭III, on its tonic | 10 |
| | in i, on V (a half close) | 9 |
| | in i, on its tonic | 3 |
| | in i, on VII | 1 |

The first half closes with a PAC in 19 of 32 major and 16 of 36 minor sonatas within its last two bars (the rest end
on a cadence earlier, or on a labelled arrival without a cadence mark). The §2.4 programme note -- minor "in i (13)",
to be checked -- is settled: 9 of the 13 are half closes on V of i, a medial pause, not a return home.

### 2.3 The rhyme between the halves' endings

Scarlatti is known for closing the second half with the first half's closing material in the tonic. Measured end-
aligned (each of A's last 16 bars, its pitch classes transposed by the home-tonic interval, a semitone of slack for
the mode change, against the bar the same distance from B's end, ≥ 60% of onsets shared, the very last bar free):
strong -- 8 or more of the 16 bars -- in 9 sonatas (K 5, 10, 17, 21, 27, 34, 48, 96, 97); partial in 40; absent in
19; median 2 bars. End-alignment misses a rhyme displaced by a cadential extension, so this is a LOWER bound; and the
sample is early. The rule to build is the strong form as an OPTION, not a law of the genre.

### 2.4 Cadences and phrases

809 cadence labels, median 10 per sonata: PAC 358, HC 250, IAC 149, deceptive 31, evaded 21. The half close is
frequent -- a phrase-level gesture, not only a medial one. Phrases (`tScoreMark`, `{` to `}`; 993): commonest 4, 3
and 2 bars (184 / 183 / 171), then 5 (101), 7, 6, 8; deciles 2 to 9 bars. Short, unequal, additive -- not the
4+4 period.

### 2.5 Harmony and the two hands

Harmonic rhythm: 1.6 / 2.2 / 3.4 chord labels per bar (quartiles). Right hand plays 1.27 / 1.53 / 2.14 times the left
hand's notes; the hands sit 11-18 semitones apart on average. Hand crossing (a left-hand onset above the right hand's
sounding notes) is rare in this sample -- under 5% of left-hand notes in 56 of 69, and over 5% in 13. Repeated notes in
the right hand: 1-5% of its onsets. Melody over a thinner accompaniment, not two-part counterpoint.

### 2.6 The journey inside the halves (third pass, 2026-10-09)

Read from the experts' LOCAL key on every chord (`tScoreChord.key_pc`, `key_minor`) against the repeat map's double
bar, 68 sonatas (`tools/mine_binary_plan.py` writes it; `data/mined/scarlatti_binary/binary_plan.yaml`):

- **A settles early.** The first half reaches the key it closes in at a median 32% of its length (major; minor 36%;
  quartiles 23-50% and 26-57%) and stays there: about two thirds of A is IN the new key -- a real modulation, not the
  periodic dances' two-bar tonicisation.
- **B reopens where A closed, or at home -- by the medial.** Major (A in V, 31): B reopens in V in 19, at home in 9.
  Minor: A in ♭III (10) reopens in ♭III 8; A in v (13) reopens at HOME 8, in ♭III 3, in v 2; A on a half close (13)
  reopens at home 10.
- **B regains the tonic early and stays.** Where B reopens away, it returns home at a median 36-39% of B; 71-76% of
  B's chords are in the home key. Where it opens home it mostly stays home (one key run in 21 of 31). A minor B
  touches iv in about a quarter of sonatas -- a partner, not the spine, and not built at G1.

## 3. What the engine has, and the gaps

- **Binary form with a real modulation.** The only binary Form is `periodic`, used by the shelved dances (minuet,
  bourrée, sarabande, hornpipe). Its medial key is a 2-bar gesture and always the dominant; it has no relative-major
  path, which 10 of 36 minor sonatas take, and no half-close-in-the-tonic first half (9 of 36).
- **Repeats.** A004 forbids a rendered repeat that the score does not engrave, and reprises are inert "pending
  repeat-barline engraving". The genre's form IS its two repeats.
- **Keyboard texture.** Melody over accompaniment in two hands. The surface algebra (`src/surface/`,
  `docs/Tier3_Design/surface_algebra.md`) is built and dormant behind `periodic.py`'s opt-in, and `workflow/todo.md`
  ties its revival to unshelving the dance family -- the same machinery this genre needs.

## 4. The design, staged (each stage ear-gated; G4 behind R7)

1. **G1 -- the form plan.** A `binary` key plan from §2.2's table: major -> V; minor -> v, ♭III or a half close on V
   of i, each drawn at its measured weight; the first half 40-54% of the length; B's journey returns to the tonic, with
   the rhyme (§2.3) an option the plan may take. A generalisation of `periodic`'s medial key, not a second form.
   *Specified 2026-10-09 (§2.6), every number drawn from the mined table, none authored:*
   - **The medial**, drawn at its measured count for the mode: major V (31) or a half close at home (1); minor v (13),
     ♭III (10) or a half close at home (13). A modulating medial is the `double-bar` slot in its key (the light
     interior close, D017); the half close is the `phrase-antecedent` slot at home (`half_cadence`, already drawn
     there). The rare closes (minor i on its tonic 3, on VII 1) are not drawn.
   - **The double bar** at a first-half fraction drawn from the measured sample (median 0.48; deciles about
     0.41-0.55), replacing `piece_total_bars // 2`.
   - **A's journey:** home, then the medial key from a settle fraction of A drawn from its mode's measured sample,
     to the double bar. A half-close medial stays home throughout A.
   - **B's journey:** B reopens in the medial key with the measured share for that medial (else at home); away, it
     regains home at a fraction of B drawn from the measured sample and stays home to the end.
   - **Where:** a pure `planner/binary_plan.py` (the draw) read by `periodic.plan_spine` only when the genre names
     its binary plan as its `plan_models:` (the slice a Form plans from), so every dance is byte-identical; `validate_periodic_invariants` takes the planned
     medial (key, slot, bar) instead of asserting the dominant at the midpoint.
   - **The genre:** `data/genres/scarlatti.yaml` -- occasion `scarlatti` on `periodic`, two voices on the
     harpsichord, 3/4 (9 of 69), its body range the measured lower quartile to median (46-70 bars). G1 renders
     through periodic's existing gait (a melody over a light bass) until G3. *Not 3/8, the commonest (23):* probed
     first, the gait's 3/8 bar holds two events and loops its motif (three `literal_repeat` errors on one seed); 4/4
     looped once and 2/4 did not compose. 3/4 is the gait's own metre and composed clean. 3/8 returns with G3's
     texture, which replaces the gait (its `comma` template is added for it, the 3/4 comma halved).
   - **What G1 does not address** (CLAUDE.md, Designing): phrase lengths and cadence rates (G2) -- the gait's spans
     stay the periodic layout; the keyboard texture and density ratio (G3); the rhyme (§2.3, an option, later); the
     repeats (G4, R7).
   - **Prediction:** four pieces (two major, two minor seeds) compose with zero checker errors. Each first half
     visibly settles in its medial key a third of the way in and the second half is home by about its 40% point;
     a listener hears ONE clear move away and back per half. The gait's 16-bar-dance phrasing stretched over 46-70
     bars will sound repetitive -- that is G2's and G3's to fix, a FLAW, not a G1 refusal.

   *As built (2026-10-09):* the miner (`tools/mine_binary_plan.py`, `analysis/binary_journey.py`), the table
   (`data/mined/scarlatti_binary/binary_plan.yaml`), the draw (`planner/binary_plan.py`, `binary_plan_load.py`), the
   spine and invariant changes (`composition_model/periodic.py`, `planner/plan_invariants.py`), the genre and its
   occasion row; tests `binary_journey_test`, `binary_plan_test`, `periodic_test`. Every dance is unchanged: it names
   no plan, and its spans' progression is now planned in the span's own key, which for a dance's dominant has the
   home mode, and the grammar walk is transposition-invariant (it starts from its own key).
   **The confirming compose** (C/1, G/2, Am/2, Dm/4): the plans realised as drawn -- C/1 in G from bar 7, double
   bar 28, home at 43; G/2 in D from 18, double bar 33, home at 51; Am/2 in C (♭III) from 20, double bar 33, home at
   49; Dm/4 a half close at 36. Three checker-clean; Dm/4 carried one checker ERROR that was not G1's (the same
   error at the same bar without the plan): the template final `final_ninth` grounded its root at the octave NEAREST
   two octaves under the soprano's arrival (`cadence_planner_octaves._FINAL_BASS_DROP`); the soprano closes low on
   the third, so the nearest was the octave below, and the bass leapt A3 -> D2 under the B♭4 of its own 9-8
   suspension (masked resolution). Four more minor seeds (Em/3, Gm/5, Cm/6, Am/7) showed it recurring: both
   `final_ninth` draws, no other family. **Fixed at its cause** (2026-10-09): the drop is a BOUND -- the lowest root at
   or above it, else the band's highest (`_root_seat`, `formal_planner_test`). Of the eight scarlatti seeds and two
   prelude_arch seeds (Dm/1003, Am/7) exactly the two faulty pieces moved; all ten are checker-clean.
   **Bob** (blind, the three clean): PASS all three, no BLOCKER. He hears one move away and one return in C/1 and
   G/2, with the close in the new key marking the middle; Am/2 blurs -- home A minor is barely asserted (G♯ in ~6
   of 70 bars) and the second half hovers between C and A minor. His faults by cause, every one the gait's, which G3
   replaces: a major-seventh leap into each cadence's leading note (3/3, the gait does not aim at the cadence's
   departure); a one-pitch drum bass and two alternating one-bar rhythms (3/3, the texture); minor home
   under-stated (the gait's natural-minor harmony, 1/1 minor seeds). The prediction held for the plan; the form is
   clear exactly where the harmony states its keys.
2. **G2 -- phrase grammar.** Phrases drawn from §2.4's distribution, HC and PAC as phrase ends at their measured
   rates; no 4+4 template.
3. **G3 -- the keyboard texture**, on the surface algebra (the todo.md trigger: it revives with the first genre
   that needs it): a right-hand line over a left-hand accompaniment at §2.5's density ratio.
4. **G4 -- repeats engraved and rendered**, if and as R7 rules (§5: after G1-G3 pass his ear, as a pair).

*Order after G1 (2026-10-09):* **G3 before G2, and G3 is parked by his ruling.** G3's texture is the surface
algebra, which he ruled (2026-09-21, finding #0372, closed wontfix) is revived only in the same breath as the
dances -- and its revival owes one decision first, where a periodic piece's LEAD LINE comes from
(`voice_led_cantabile` sings a head no periodic planner draws; the designed `sequence_head` was never registered).
A non-dance periodic genre needing it is his call to make, not a session's. G2's phrase cadences, built on the gait
G3 replaces, would add stop-start joints to a texture that already never breathes (Bob, G1: two one-bar rhythms
over a drum bass) -- the toccata body's one-bar cadence chain was refused for exactly that -- so G2 follows G3.

## 5. Rulings

- **R7 -- decided 2026-10-09 (unattended, under his "make sensible decisions yourself"): A004 is KEPT.** The genre
  writes each half out once, and no repeat is heard that the score does not show. A004 is his own ruling, and lifting
  a law is not a session's call. The decision costs the build nothing now: G1-G3 (form plan, phrase grammar, texture)
  never depended on it. G4 is the condition A004 itself names for reviving reprises ("pending repeat-barline
  engraving"): engrave the repeat barlines, then render what they show. It is built only once G1-G3 have passed his
  ear, and it goes to him as a rendered pair (halves once / halves repeated). His word reverses this decision at any
  point without undoing work.
  *The question as it stood:* lift A004 for a genre whose form is repeated halves, with repeat barlines engraved --
  or keep A004 and write the halves out once (no repeat heard). Without the lift the genre is a binary sonata that
  never repeats, which is not what the corpus is.
- Following the corpus unless vetoed: the minor-mode first half takes ♭III and the half close as well as v (§2.2);
  the rhyme is an option, not a law (§2.3).
