# The scarlatti TWO-TUNE figure -- one hand, two interleaved tunes

2026-10-11. Status: **T1, T2 BUILT (S10, S11); T3 BUILT, at least his rates (S12-S14); returns carry their topics
(S15); T4, T5 to build, in order (the operator, S8).** Checked 2026-12-07: T4 and T5 are still unbuilt; the genre is
`essercizio` (`data/genres/essercizio.yaml`, `--genre essercizio`), renamed from `scarlatti` (S8). The rules and their parameters are measured on the 69 DCML sonatas and
validated by the operator's ear; a hand-written audition of seven topics to these rules was judged *"instantly
scarlatti, even without the bass"*. Grounded in the study of 2026-10-11 (S2, data and scratch tools in
`D:\Downloads\serenda\scarlatti_zigzags`), the phrase plan (`scarlatti_phrase_design.md`) and the code S6 names.

## 0. Verdict

The operator: *"I can see that they are statistically similar but they sound vastly different. Why?"* None of the
W4 scorecard's rates explained it; ablating Scarlatti (removing his literal repeats, filling his rests) did not
remove the Scarlatti sound. Listening to K2's right hand alone, he found it: **a pseudo two-voice zigzag** -- one hand
plays two interleaved tunes, alternate notes, heard as a duet (K2 b3, b7-8).

| | Scarlatti (69 sonatas) | ours (scarlatti_cadences + scarlatti_heads, 8 pieces) |
|---|---|---|
| qualifying two-tune topics | in 55 of the 66 sonatas with zigzags; median 4 per sonata, 19% of bars [P10 4%, P90 50%] | none qualify |
| longest two-tune run | median 9 notes (3/8 sonatas); runs of 8+ in 16 of 23 3/8 sonatas | 3-5 notes |
| share of right-hand notes in a two-tune run (pre-cut detector) | 3/8 median 0.30 | 0.03-0.10 (one 0.25) |

Our right hand is ONE voice-led line by construction (`melody_fill.fill_line`, S1); it zigzags only in passing, a
flick of 3-5 notes, too short for the ear to split. So the design is a **two-tune figure**: plan tune A and tune B
over the harmony, then interleave them note by note -- a new kind of right-hand bar alongside STATE / RESTATE / FREE.

## 1. What we have

- **Right hand:** `surface_figure.sequence_head` -> `melody_fill.fill_line` (`src/surface/melody_fill.py:266`): one
  line, bar by bar from the figure plan's roles (STATE / RESTATE / FREE), aimed at the phrase goals. The grip surface
  (`surface_grip*`) adds chord tones under the line and never moves a line pitch.
- **Rhythm:** `figure_cells` -- each bar's planned cell from the figure plan (`planner/figure_plan.py`).
- **Phrase plan:** phrases, cadences, NEW / RETURN material, texture and contour per phrase (P1-P4, H1 built).
- **Prior art in the repo** (searched 2026-10-11): duetto/invention Device E "implied polyphony"
  (`counterpoint/arpeggiate.py:72`, landed) swings between chord tones on fixed 4-note patterns -- neither band is a
  tune; `realizer/realize_osc_axis.py` is a held pitch against a chord tone, dark everywhere; the cello upper-strand
  design was deleted; the "fourth/fifth pivot chain" (`data/mined/preludes/opening_dossier.md:54`) was mined, never
  built. **Not re-proposing a refutation:** `cello_prelude.md:570, 2829` refutes a FIXED slot-to-voice assignment
  across a cello figure's bars (slot 3 is not always the fifth). Here the assignment holds only inside a zigzag run,
  where the up-down alternation forces it, and it is measured (S2.2: 81% of his labelled bars recovered).

## 2. The figure (his definition, his rulings of 2026-10-11)

### 2.1 Definition

1. **Zigzag:** the line's direction flips on every note (up, down, up, down).
2. **Two tunes:** the even notes are one tune, the odd notes the other; tune A always above, tune B always below
   (no crossing). The ear separates them by that fixed up/down role, even when they are close.
3. **Same direction:** A and B move the same way; the shared direction may turn (one tune may turn a note before the
   other). One tune may HOLD (a pedal); if NEITHER moves it is a trill, not two tunes.
4. **Melodic distance:** the A-B distance is not fixed (they are NOT parallel); it is chosen note by note to be
   melodic.
5. **Alternate, never together:** every note sounds alone in the hand. A and B struck together (A on top of a chord,
   K19 b28-30) is no alternation and no two tunes.
6. **Not a disguised trill:** the note on the beat must reach its partner by a 3rd or more. A beat note whose partner
   is a 2nd away is a scale with neighbours, a "rising trill" (K18 b22), not two tunes.
7. **Long enough to be heard:** separation is a function of spacing and length (his listening test,
   `separation_test.mid`): just recognisable at 10 notes when tight (a 3rd), 6 when wide (an octave); with decent
   separation 5 works. Length dominates: a summed-distance score is wrong. The working minimum:

   | A-B spacing (median neighbour gap) | minimum notes in the topic |
   |---|---|
   | 3rd | 10 |
   | 4th | 8 |
   | 5th | 6 |
   | 6th - octave | 5 |

8. **The topic, not the run, is what the ear accumulates:** a run plus its immediate restatements (literal or
   sequenced, starting within two bars) counts as one topic. 45% of his qualifying topics reach their length only by
   restating a short figure (K2 b14/16/18/20, K31 every other bar, K33 b1-3 three times).

This matches the perception literature: van Noorden's temporal coherence boundary (1975) -- whether alternating
tones split into two streams depends on their interval, the tempo and the sequence's duration (Bregman's auditory
scene analysis). Musicology knows the device as compound melody / implied polyphony (above all in Bach's solo string
works); a measured catalogue of it in Scarlatti was not found in a first search (S9).

### 2.2 Evidence

- **Detector** (S2.1 as code; scratch `zigcat.py`, `zigtopics.py`): on his labelled bars (K2 34 bars, K23 b9-11,
  K25 b1-15, K27 b4-6, K31 b13-21, K33 b1-3) it finds 51 of 63 (81%; "85% right is enough" -- the operator); both
  passages he rejected (K18 b22, K19 b27-30) are correctly out. The misses: K2's eighth-note triples b23-27 and two
  8-note runs at a 3rd (K2 b31, b72) that his own test says are too short.
- **Corpus:** 1,868 right-hand zigzag runs -> 1,382 after splitting at notes struck together -> 219 cut as disguised
  trills -> 850 topics, **294 qualifying** (568 runs, ~4,550 notes) in 55 sonatas.
- **Audition:** seven topics hand-written to S3's rules (`scarlatti_zigzags\audition\topics_rh.mid`): "instantly
  scarlatti, even without the bass".

## 3. The rules (how a two-tune topic is built)

Every qualifying run, cut where its rule changes, is rebuilt exactly by one of six rules (95% of zigzag notes
covered before the S2.1 cuts). Two layers combine: the HARMONY layer (which notes are chord tones) and the SHAPE layer
(how the tunes move). Measured on the 517 rule segments of the qualifying right-hand runs (`parameters.md`):

| rule | share | definition | his commonest choices |
|---|---|---|---|
| **arpeggio** | 38% | both tunes on chord tones | lower tune on the root 50%, upper on the 3rd 37% / 5th 34%; each tune moves mostly BY STEP (down 2nd 28%, up 2nd 18%) as the chords change -- two voices leading through the progression; harmony changes inside 79% |
| **pair sequence** | 32% | a two-note cell (A and B at a distance) moved by a constant scale step; the cell may widen or narrow by one step | 16ths 99%; cell a falling 3rd 36% (a rising 2nd 13%, a falling 7th 10%, a falling 6th 9%); moves down a 2nd 64% (up a 2nd 13%, down a 3rd 12%); 2-4 cells |
| **pedal** | 17% | one tune holds while the other moves | the LOWER (inner) tune holds 70%; held degree 3 34%, 2 21%, 5 19%, 1 14%; the moving tune steps (up 2nd 30%, down 2nd 20%) |
| **chord tones + stepping tune** | 9% | one tune on chord tones, the other stepping between them through passing notes | the lower tune takes the chord tones 68%; the stepping tune down 54% / up 39% |
| **both tunes step** | 4% | both move by step | converging 60%, distance kept 35% |
| 4-note cell sequence | 1% | a cell of two pairs, sequenced | rare: not built |

Common to all: 16ths 89%, 8ths 11% (the up-down TRIPLES: x, a leap up, a step below x -- K2 b21 D5 A5 C#5, counted
separately, 3 notes, restated); opens on tune A 56%; opens on a longer note 3% (not built in T2); direction down
51%, up 42%; segments 4-5 notes, 1-2 bars; longer stretches are chains of segments (the rule changes where the
harmony changes 54%, where a tune turns 44%, at a barline 31%).

**Left hand** (same pipeline, line = lowest note; not yet checked by ear): the SAME six rules, other weights --
arpeggio 66% (both tunes mostly on the root: broken octaves and root-fifth), pedal 19% with the UPPER tune holding
73% on the root (degree 1 / 5: tonic and dominant pedals), pair sequence 10% and rising. The pedal mirrors the right
hand's: **in both hands the inner tune (the thumb's) holds.**

## 4. Placement (where topics go; `placement.md`)

- Median 4 topics per sonata, covering 19% of its bars; ~3 bars between topics (P90 21).
- Both halves (second 57%), evenly spread within each half.
- **Phrase openings and continuations, not approaches:** 52% start in the phrase's first third; 66% end well before
  the phrase's end; only 17% lead straight into a cadence.
- Key: home 57%, dominant 27%, relative 12%. Harmony at the start: dominant 33%, tonic 32%.
- Neighbours: another topic 26%; otherwise other figuration, chords (~20%) or a scale.

## 5. Generation (planned, executed, checked once -- the ruling "plan, not search")

A **TwoTunePlan** per topic, drawn by the phrase plan; executed by a fill that makes every pitch choice from the plan
and the harmony, with no candidate search. The checker verifies once; a fault is a bug.

### 5.1 Planning (phrase plan, `planner/phrase_plan.py`)

Per NEW phrase, draw whether it carries a topic (the measured rate: 4 per sonata, 19% of bars, at phrase openings --
S4), its start bar (the phrase's first third) and its rule (S3's shares). The topic's length is drawn from his
qualifying-topic distribution (median 12 notes) and must meet S2.1(7) for its spacing; a topic shorter than its
minimum is planned as a figure stated and RESTATED (literal or sequenced, the next bar or every other bar -- his K2
b14-20 pattern) until it is. A RETURN phrase restates its source's topic (P2's rule, unchanged). The topic's bars are
marked in the figure plan with a new role **TWO_TUNE** (beside STATE / RESTATE / FREE), carrying the TwoTunePlan;
their rhythm cells are even 16ths (8ths for triples).

### 5.2 Execution (`surface/two_tune_fill.py`, called by `fill_line` for TWO_TUNE bars)

1. **Pair grid:** the topic's notes are pairs on the beat grid (the beat note, then its partner); tune A or B first
   per the plan (A 56%).
2. **Tune B and tune A as scale-degree sequences**, per rule, over the grid's harmony at each pair:
   - *arpeggio:* B on the root (or the chord tone nearest its previous note, by step where the chord allows), A on
     the 3rd/5th above it, each tune moving to the nearest chord tone of the next harmony -- two voices leading by
     step through the progression;
   - *pair sequence:* the cell (drawn: falling 3rd ...) on the first pair's chord, moved by the drawn step for each
     next pair, diatonically; the beat note a chord tone, its partner may pass;
   - *pedal:* the inner tune (B in the right hand) holds a chord tone (degree 3 / 2 / 5 / 1 as drawn), the outer tune
     steps (or arpeggiates) in the topic's direction;
   - *chord tones + stepping tune:* B on chord tones, A stepping through passing notes (or the reverse, 32%);
   - *triples:* x on the beat, a leap up to a chord tone, a step below x.
3. **Interleave** A and B on the grid; assert S2.1's definition on the result (zigzag, no crossing, not a trill,
   beat partner >= a 3rd, length met) -- a failing assertion is a bug in the plan, never a reason to search.
4. **Entry and exit:** the first note is reached from the line before within the compass (as `_reached_anchor` does
   for a STATE bar); the last note hands over to the next bar's goal.

### 5.3 What the topic forbids elsewhere

- **No chords in the right hand on TWO_TUNE bars** (S2.1(5)): the grip plan never offers those onsets -- a
  construction rule like its existing exclusions (`scarlatti_phrase_design.md` S2.3(3)).
- The left hand keeps its beat bass; T4 (S7) gives it its own two-tune topics.

## 6. Contracts, risks and walls

- **The checker reads the right hand as ONE line.** A zigzag's alternating leaps may trip melodic rules written for
  one voice. Before T2, run `tools/check_piece_cli.py --metre 3/8` on `audition\topics_rh.mid`'s notes (with a plain
  bass) to see what fires; if a melodic rule misreads the two tunes, the fix is to let the checker read the tunes
  (a `.lines`-style sidecar naming tune A / B), not to weaken the figure.
- **Harmony grid resolution:** S3's arpeggio needs the harmony per pair (the beat); the grid gives it per bar or per
  beat -- check before T2.
- **Every compose under `timeout 180`, stdin from /dev/null** (the law); stress-screen 24+ seeds before landing.
- **Search prior attempts:** done for this design (S1); the cello refutation is answered there.

## 7. Stages

- **T1 -- the analysis into the repo:** the detector, the topic cut, the rule segmentation and the parameters
  (scratch `zigcat.py`, `zigtopics.py`, `zigparams.py`, `zigplace.py`) become `src/analysis/style/two_tunes.py` plus
  `tools/research/scarlatti_two_tunes.py`, with tests on his labelled bars (S2.2's 51/63 and the two rejections); the
  scorecard gains three measures: topics per piece, share of bars in topics, longest topic.
- **T2 -- the right-hand fill:** `two_tune_fill.py` with arpeggio, pair sequence, pedal, chord + stepping and the
  triples; first composed on a fixed plan (the seven audition topics as golden tests: the fill must reproduce them
  from their plans).
- **T3 -- placement:** the phrase plan draws topics (S5.1); the grip plan skips their onsets; audition: one major and
  one minor piece, different seeds, beside the previous delivery.
- **T4 -- the left hand:** the same fill with the left-hand settings (S3), after an ear check of his left-hand topics
  (`scarlatti_zigzags\left_hand\topics.csv`).
- **T5 -- the scorecard gate:** ours within his P10-P90 on the three new measures.

## 8. Decisions for the operator -- ruled 2026-10-11

1. The working length minimum (S2.1(7)): 10 / 8 / 6 / 5 -- **yes**.
2. Openings on a longer note (3%) and the 4-note cell (1%): left out -- **yes**.
3. Order: **T1 to T5 in order**.

(Also ruled the same day: the genre is to be renamed `essercizio`, Scarlatti's own title; the corpus DB keeps its
name. DONE 2026-10-11 on his word, before T4: `--genre essercizio`, the four composes byte-identical to S14's.)

## 10. T1 as built (2026-10-11)

- **Library** (`src/analysis/style/`, each module under M008's caps): `two_tune_runs.zigzag_runs` (S2.1 (1)-(3) over
  `Onset.line`), `two_tune_topics` (`pieces`: split at chord onsets, the beat-partner trill cut; `topics`: spacing,
  restatement within two bars, `MIN_NOTES` 10/8/6/5), `two_tune_rules` (the five rules S3 builds; the 4-note cell
  left out, S8), `two_tune_segments` (the exact cover by rule segments), `two_tune_measures` (the scorecard's three
  measures). Chord roles reuse `analysis.keyboard_grips_shape.line_role` (L017).
- **Tools:** `tools/research/scarlatti_two_tunes.py` (the study: counts, the check against his ear, each rule's parameters per
  staff, placement; `--csv` writes every topic); `tools/research/scarlatti_style_scorecard.py` reports the three measures.
- **Tests:** `tests/two_tunes_test.py` -- must-reject first (a trill, a scale with neighbours, tunes struck together,
  crossing tunes, a topic too short for its spacing), then restatement, rules and segments, the measures.
- **Reproduces the study:** RH 1,868 runs -> 1,163 pieces -> 854 topics, **294 qualifying** in 55 sonatas; his ear
  **51 of 63** (81%), both rejections out; LH 214 qualifying in 47. Rule shares and parameters as S3 (RH arpeggio 37%,
  pair sequence 34%, pedal 16%: the lower tune holds 73%; LH pedal: the upper tune holds 94%, degree 1 53%).
- **The scorecard gate (T5's target):** Scarlatti 3/8 median [P10, P90] -- two-tune topics 4 [0.2, 12], bar share
  0.12 [0.003, 0.45], longest topic 15 notes [1.2, 33.6]; ours (scarlatti_cadences + scarlatti_heads): **0 on all
  three, OUT.**

## 11. T2 as built (2026-10-11)

- **The plan:** `common/domain_two_tune.py` -- `TwoTuneBar` (rule, start, upper_first, cell, move, fixed_upper,
  degree) and `two_tune_faults`, the one statement of what makes the choices a two-tune figure (the bar refuses a
  fault; the planner draws only fault-free rows). `FigurePlan.two_tunes`: one entry or None per piece-bar.
- **The fill:** `surface/two_tune_pairs.py` (each rule's next pair; the tunes turn round at the compass edge or where
  they would close to under a 3rd -- the executor never backtracks) and `surface/two_tune_fill.py` (`seat`: a pair
  sequence starts on the chord tone nearest the anchor from which the whole topic stays in compass, a pedal on the
  planned degree nearest it, a chord stepping on the anchor or, where its first pair would leave the compass or have
  no pair to move on to, the nearest chord tone from which it has one (#528, Gm/51); `two_tune_bar` interleaves and asserts S2.1 -- zigzag, no crossing, never a repeat;
  `in_line`: `fill_line`'s hook, a topic never on the span's landing bar and continued only within one local key).
- **The hook:** `melody_fill.fill_line` takes `two_tunes`; a planned bar is written by the fill, every other bar as
  before. To take it without growing the over-cap module (M008), the landing (`_clausula`, `_landing`) moved to
  `surface/melody_landing.py` and `_chord_tones_near` to `surface/melody_chord_tones.py`, unchanged (172 -> 160
  statements). The triples are written by the fill but not drawn (T3).
- **Tests:** `tests/two_tune_fill_test.py` -- the malformed plans refused first; then each rule's notes exactly: the
  pair sequence G5 E5 F5 D5 E5 C5 | D5 B4 C5 A4 B4 G4 (audition topic 1), the arpeggio C4 G4 E4 C5 G4 E5 (K2 b3's
  shape), the pedal G4 E4 A4 E4 B4 E4 (K23 b9's), chord tones under a stepping tune C6 F5 B5 C5 A5 A4, the triple
  D5 B5 C5 (K2 b21's), and the turn at the compass edge.
- **Risk 1 (S6) cleared:** the checker on the audition topics (with a placeholder bass) fires no melodic rule on the
  zigzags; its one ERROR was a parallel octave between a topic's last note and the placeholder bass -- the real
  bass (`beat_bass`, which prices against the line) must keep clear of it, checked at T3's compose.
- **Confirmed:** with no topic planned, scarlatti C/1 and Am/2 compose byte-identical before and after (the patch
  recipe, `workflow/git_sop.md`).

## 12. T3 -- the draw (2026-10-11)

**Built:** `tools/research/mine_two_tunes.py` -> `data/mined/scarlatti_binary/two_tunes.yaml` (the 3/8 sonatas' 355 expert
phrases, 79 holding a qualifying topic's start; offset median 2 bars, length median 3 bars; 520 rule rows over all 69
sonatas, `analysis/style/two_tune_params.py`); `planner/two_tune_load.py`; `planner/two_tune_plan.py` (S5.1 -- per NEW
phrase, on stream salt 971); `planner/phrase_figures.py` (the arpeggio flags then the topics, one call in
`periodic.py`, gated on the `sequence_head` right hand); `phrase_material.restate_figures` copies a source's topic
into its return. The triples are not drawn (restated bar after bar on one chord they are the checker's
literal_repeat; K2 places them between other bars -- a later stage). Tests: `tests/two_tune_plan_test.py`.

**Written prediction** (before the confirming compose of C/1, G/2, Am/2, Dm/4 -- two major, two minor, E012):
- each piece carries 1-4 topics (about 8 new phrases x 22%, plus returns copying theirs), each 2-4 bars of even 16ths
  in the right hand opening its phrase, ~5-12% of the piece's bars; the trace names them (`L1 Two tunes`);
- the moved notes: the topic bars' right hand, and the bars after a topic in its span (they open within a sixth of
  the topic's last note) -- roughly 10-25% of right-hand notes; the left hand moves only where `beat_bass` prices
  against the new line;
- the scorecard's two-tune measures leave zero: topics 1-4, bar share 0.05-0.12, longest topic 12-24 notes;
- must NOT appear: a fill assertion (compass, zigzag, crossing), a checker ERROR on a topic bar (parallel_perfect
  against the bass, literal_repeat), right-hand chords on a topic bar.
- Hard stops: a fill assertion; a checker ERROR the topic causes; any surprise.

**The first compose STOPPED (a surprise, 2026-10-11):** C/1 and G/2 refused at the fill's own assertions -- C/1 a
topic (bars 6-8) continuing across a figuration span's start, G/2 a topic (bars 1-3) on a span's landing bar; Am/2
and Dm/4 composed. Root: the draw took a phrase's music for one figuration span, but the spans are cut differently
from the phrase plan's phrases. **Redesign:** the draw runs over the FIGURATION SPANS (a topic inside one span, never
on its last bar) and after the returns restate their sources (`planner.phrase_figures.restated_figures`, replacing
the `restate_figures` call in `periodic.py`); a span holding a return's bar carries no topic, and a return no longer
copies its source's topic (that copy is removed, not left dead). The prediction above stands.

**The second compose (all four 0 errors; Bob: no blocker) and the operator's ear:** only C/1 bars 29-34 is heard as
two tunes. G/2 and Am/2 bars 1-3 are broken octaves -- one tune doubled; Am/2 bars 38-39 is a pair sequence whose
tunes run in parallel 4ths -- one line in sequence ("they don't move in parallel, that's the point"); Dm/4 has none.
(Bob praised Am/2 bars 38-41 as a good descent, which is not hearing two tunes.) **Three fixes:**
1. a pair sequence's partner takes the chord tone within a step of its planned place, so the tunes' distance moves
   with the harmony (`two_tune_pairs.partner`);
2. an arpeggio's tunes an octave apart (three chord tones) is a fault: one tune doubled (`two_tune_faults`, his
   ruling);
3. (superseded by S14: a plan to at least his rates) the draw walks each span BAR by bar at the measured per-bar start rate (his 3/8 sonatas: 114 topics in 2,706
   bars, 4.2%), several topics a span: our spans run 10-13 bars where his phrases median 5, so a per-phrase rate
   under-drew them (the table's `bars_total` / `starts` replace the per-phrase `phrases` / `with_topic` / `offset`).

Prediction for the third compose: 2-4 topics a piece (fewer than his ~5 per 3/8 sonata: returns and landing bars are
excluded), no broken octaves, pair sequences whose tunes' distance changes; still 0 checker errors.

(Checked and REFUTED, 2026-10-11: the four pieces' cadence gaps (median 8) suggested our phrases run longer than his
(median 5). The phrase planner itself over 400 seeds draws new phrases at median 4 [P25 3, P75 7, P90 10] against
his 5 [3, 8, 14], length by length within a point or two of his shares; the four pieces' 8s were seed noise (G/2 and
Am/2 share a seed, and G/2's returns copied two 8-bar phrases three times). No change to the phrase plan.)

## 13. The pieces' length (2026-10-11, the operator: "are our pieces about the same length as Scarlatti's?")

No: ours ran 52-70 bars; his 23 sonatas in 3/8 run median 116 bars [P25 75, P75 152] (all 69, every metre: 70 [47,
113]). `data/genres/scarlatti.yaml` set `body_bars_range: [46, 70]`, "the measured lower quartile to median" -- of all
69 sonatas, every metre: G1 composed in 3/4, and when the genre moved to 3/8 (half a 3/4 bar) the range stayed. Now
[75, 116] (`data/genres/essercizio.yaml` since the rename), his 3/8 sonatas' lower quartile to median. The binary plan draws proportions (`planner.binary_plan`), the
phrase plan gaps, the two-tune draw a per-bar rate: nothing else assumed the shorter piece.

## 14. At least his rates (2026-10-11)

The operator after the third delivery: *"still few two tunes, why still wrong???"*, then *"two tunes are signature
scarlatti, as are repeats. which must achieve at least his rates, never less"*.

**Why too few** (the S12 draw over G/2's real spans, 500 seeds): a per-bar CHANCE at his rate (0.091 per eligible bar)
drew 6.2 starts a piece, but 1.65 were rejected as too long for the room left in their span (many spans are 1-3 bars;
a restated topic draws 2-7 statements) and more were lost to an existing topic or the bar beside one: 2.95 topics and
7.5% of bars, against his 4.5 and 16.5%. A chance can only average his rate; a loss after it only lowers it.

**The draw is now a plan** (`planner.two_tune_plan`): a piece of P bars carries at least his 3/8 sonatas' pooled rates
over P bars, each rounded up -- topics (114 starts in 2,706 bars), bars inside topics (447 in 2,706, the table's new
`topic_bars`) and restated topics (67 of his 114). Topic after topic is drawn (shape, rule, row as before; restated
shapes alone until the restated target is met) and placed among the free bars where it fits whole, never beside
another topic; where none fits whole it is trimmed to the widest room left that still meets its spacing's minimum.
Where no such room is left the piece's free spans cannot carry his rates: an assertion, never a shortfall. Over the
four T3 pieces' real spans, 500 seeds each: no refusal; topics median 6 (C/1 5) [5-10], bars in topics 18%, restated 4-5.

**The shifts re-measured tune-aligned.** A restatement may start a note later than the figure it restates
(`two_tune_topics.alignment`), so first note to first note compared one tune's note with the OTHER tune's: every
one of the 20 shifts of +-6 was that artefact (C/1's "no legal gait bass line" under a +6 restatement). Measured from a
note to the same tune's note: -4..+4, and +7 twice (an octave).

**Returns** still carry none (S12; superseded by S15): the targets are met without them. Whether a return should restate its source's
topic, as his do, is the operator's question (asked with this delivery).

**Prediction** (the confirming compose of C/1, G/2, Am/2, Dm/4):
- each piece at least its targets: C/1 >= 4 topics / 14 bars / 3 restated; the others >= 5 / 18-19 / 3; the trace
  names them (`L1 Two tunes`); most topics restated a bar at a time, shifts within a 5th (or an octave);
- the moved notes: every topic bar's right hand and the bars after each in its span, roughly 25-40% of right-hand
  notes; the left hand where `beat_bass` prices against the new line;
- 0 checker errors; must NOT appear: a fill assertion (compass, zigzag, crossing, the local-key continuation), a
  "no legal gait bass line", a checker ERROR on a topic bar (parallel_perfect, literal_repeat).
- Hard stops: any of those; any surprise.

**The fourth compose STOPPED:** C/1 and G/2 composed; Am/2 and Dm/4 died "no legal gait bass line", each on the first
downbeat of a PEDAL topic that opens a span (Am/2 bar 7, Dm/4 bar 26). So C/1's earlier death was not the +6 shift
(that was an artefact all the same). **Root:** every downbeat under the gait bass needs a consonant chord tone below the
melody; `next_pair` snaps a later bar's first note to a chord tone (the accent), but the topic's first pair (`seat`)
did not -- a pedal held its planned KEY degree blind to the chord (degree 2, 21% of his rows, over a chord without it)
-- nor did a later bar whose first note is the HELD tune. His evidence: the held note is a chord tone where his pedal
starts 73 of 88, at 401 of its 463 notes. **Fix:** the pedal holds the planned degree where the opening chord holds it,
else the chord tone nearest the anchor; whichever note sounds first in the topic is a chord tone; a held tune sounding
first on a later downbeat moves to that bar's chord (`two_tune_fill.seat`, `two_tune_pairs._move`). The draw is
unchanged, so the prediction above stands for the fifth compose.

**The fifth compose:** all four composed; Am/2, Dm/4 and G/2 0 errors, C/1 two `unresolved_struck_second` ERRORs (bar 32
beat 3, bar 39 beat 2: the right hand's two-tune note and the left hand a literal 2nd apart, both leaping on). **Root:**
the moving bass (`beat_bass`) takes a weak-pulse dissonance as a cost, which is no error while the melody steps on; a
zigzag never steps on, so a 2nd struck under it is the checker's ERROR, and generators are hard on ERROR kinds. **Fix:**
`GaitBassBeat.mel_leaps_on` (set by `beat_bass` from the checker's own `steps_on_any`) refuses a bass candidate a
literal 2nd under a melody note that leaps on (`gait_bass._gait_bass_candidates`; default False, every other bass
untouched).

**The sixth compose (2026-10-11): all four 0 checker errors.** Topics as planned: C/1 7, G/2 5, Am/2 6, Dm/4 5 (all
but four restated a bar at a time). The scorecard's detector on the four (it was 0 on every measure before T3): topics
median 7 [6.3, 7.7] against his 4 [0.2, 12]; bar share 0.24 [0.22, 0.26] against 0.12 [0.003, 0.45]; longest topic
36.5 notes against 15 [1.2, 33.6] -- OUT: Dm/4's 8-bar pair sequence (48) and G/2 (43), runs of his own measured lengths
(his bars sample holds 9 and 10). At least his rates on every measure, as ruled. Delivered to
`d:\downloads\serenda\scarlatti_two_tunes` with a README naming every topic's bars.

## 15. Returns carry their sources' topics (2026-10-11)

The operator: *"returns carry topics"* (his returns restate their sources' figures, two tunes included; S14 left ours
bare). **Built** (`planner.two_tune_plan`): the draw still runs after the returns restate their sources' figures and
places NEW topics only in spans without a return's bar; a topic on bars a return copies is placed only where every such
return takes it WHOLE -- inside one of the return's spans, before its landing bar, no topic beside it -- and is written
there too, counted toward the targets. A return of a return carries its first source's topic (G/2: 100-102 <- 59-61 <-
55-57). A topic a return would copy only in part is never placed (`_offsets`); `phrase_material` is unchanged (the copy
of the figure rows already precedes the draw, and the topic's marking writes the same rows on source and copy).

**Checked by the draw alone** (the operator: no recompose, no tests), the four pieces' real spans and returns, 300 seeds
each: no refusal; topics median 5-7, bars in topics 19-20%, of them a median 4-8 topic bars in returns. Tests written,
not run: `tests/two_tune_plan_test.py` (a return carries its source's topics whole, a return of a return too; a topic a
return would copy in part is never placed).

## 9. Sources

- The study files: `D:\Downloads\serenda\scarlatti_zigzags` -- `catalog.csv/.md` (every run), `topics.md/.csv` (the
  cut), `parameters.md`, `placement.md`, `left_hand\`, `excerpts\`, `separation_test.mid`, `audition\`.
- Perception: van Noorden (1975), temporal coherence and fission boundaries, as summarised by Almonte, Jirsa, Large &
  Tuller (2005) and Christiansen et al. (2012); Bregman, auditory scene analysis.
- Corpus: the DCML Scarlatti corpus (69 of K1-100; Hentschel, Rammos, Neuwirth & Rohrmeier 2025, Scientific Data).
- Not found in a first search: a systematic, measured study of compound melody in Scarlatti (closest: the Princeton
  CDH pattern-analysis project, Lumbroso, 2020-22, results unconfirmed).
